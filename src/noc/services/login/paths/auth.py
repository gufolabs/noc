# ----------------------------------------------------------------------
# /api/auth/auth/ handler
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import codecs
import logging
from typing import Annotated
from urllib.parse import quote

# Third-party modules
import cachetools
from fastapi import APIRouter, Cookie, Depends, Header, Request
from fastapi.responses import JSONResponse

# NOC modules
from noc.config import config
from noc.core.service.deps.service import get_service
from noc.models.apikey import APIKey
from noc.services.login.service import LoginService

from ..auth import (
    authenticate,
    get_user_from_cert_subject,
    get_user_from_jwt,
    register_last_login,
    set_jwt_cookie,
)

router = APIRouter()
logger = logging.getLogger(__name__)


def _client_host(request: Request) -> str:
    """
    Return client host or 'unknown' if not available
    """
    client = request.client
    return client.host if client else "unknown"


PINHOLE_PATHS = {
    "/",
    "/api/login/login",
    "/api/login/is_logged",
    "/api/login/token",
    "/api/metricscollector/send",
}


def encode_user(user: str) -> str:
    """
    Encode username to be passed via Remote-User.

    Args:
        user: User name.

    Returns:
        encoded user name.
    """
    return quote(user)


@router.get("/api/auth/auth/", tags=["auth"])
@router.post("/api/auth/auth/", tags=["auth"])
@router.put("/api/auth/auth/", tags=["auth"])
@router.head("/api/auth/auth/", tags=["auth"])
@router.delete("/api/auth/auth/", tags=["auth"])
@router.options("/api/auth/auth/", tags=["auth"])
@router.patch("/api/auth/auth/", tags=["auth"])
@router.trace("/api/auth/auth/", tags=["auth"])
async def auth(
    request: Request,
    svc: Annotated[LoginService, Depends(get_service)],
    jwt_cookie: Annotated[str | None, Cookie(alias=config.login.jwt_cookie_name)] = None,
    private_token: Annotated[str | None, Header(alias="Private-Token")] = None,
    authorization: Annotated[str | None, Header(alias="Authorization")] = None,
    original_uri: Annotated[str | None, Header(alias="X-Original-URI")] = None,
    remote_cert_subj: Annotated[str | None, Header(alias="X-Remote-Cert-Subject")] = None,
):
    """
    Authenticate request. Called via nginx's auth_proxy
    """
    if original_uri and is_pinhole(original_uri):
        # Pinholes to endpoints without authorization
        return JSONResponse({"status": True}, status_code=200)
    if remote_cert_subj:
        cert_user = get_user_from_cert_subject(remote_cert_subj)
        logger.info("Remote party certificate subject: %s", remote_cert_subj)
        logger.info("Pinning to user %s", cert_user)
    else:
        cert_user = None
    if jwt_cookie:
        return await auth_cookie(request=request, jwt_cookie=jwt_cookie, pinned_user=cert_user)
    if private_token:
        return await auth_private_token(
            request=request, private_token=private_token, pinned_user=cert_user
        )
    if authorization:
        return await auth_authorization(
            request=request, authorization=authorization, svc=svc, pinned_user=cert_user
        )
    logger.error("[%s] Denied: Unsupported authentication method", _client_host(request))
    return JSONResponse({"status": False}, status_code=401)


async def auth_cookie(
    request: Request, jwt_cookie: str, *, pinned_user: str | None = None
) -> JSONResponse:
    """
    Authorize against JWT token contained in cookie
    """
    try:
        user = get_user_from_jwt(jwt_cookie, audience="auth")
        if pinned_user and user != pinned_user:
            msg = "User doesn't match certificate"
            raise ValueError(msg)
        return JSONResponse(
            {"status": True}, status_code=200, headers={"Remote-User": encode_user(user)}
        )
    except ValueError as e:
        logger.error(
            "[Cookie][%s] Denied: %s", _client_host(request), str(e) or "Unspecified reason"
        )
        return JSONResponse({"status": False}, status_code=401)


async def auth_private_token(
    request: Request, private_token: str, *, pinned_user: str | None = None
) -> JSONResponse:
    """
    Authenticate against Private-Token header
    """
    reason = None
    remote_ip = _client_host(request)
    user, access = get_api_access(private_token, remote_ip)
    if user and access and (not pinned_user or user == pinned_user):
        return JSONResponse(
            {"status": True},
            status_code=200,
            headers={"Remote-User": encode_user(user), "X-NOC-API-Access": access},
        )
    if not user:
        reason = "API Key not found"
    elif not access:
        reason = "API Key has no access"
    elif pinned_user and user != pinned_user:
        reason = "User doesn't match certificate"
    logger.error(
        "[Private-Token][%s|%s] Denied: %s",
        user or "NOT SET",
        remote_ip,
        reason or "Unspecified reason",
    )
    return JSONResponse({"status": False}, status_code=401)


api_key_cache = cachetools.TTLCache(100, ttl=3)


@cachetools.cached(api_key_cache)
def get_api_access(key: str, ip: str) -> tuple[str | None, str]:
    """
    Cached API key data
    Args:
        key: API Key value
        ip: Client IP
    """
    return APIKey.get_name_and_access_str(key, ip)


async def auth_authorization(
    request: Request, authorization: str, svc: LoginService, *, pinned_user: str | None = None
) -> JSONResponse:
    """
    Authenticate against Authorization header
    """
    if " " in authorization:
        schema, data = authorization.split(" ", 1)
        if schema == "Basic":
            return await auth_authorization_basic(
                request=request, data=data, pinned_user=pinned_user
            )
        if schema == "Bearer":
            return await auth_authorization_bearer(
                request=request, data=data, svc=svc, pinned_user=pinned_user
            )
        if schema == "Apikey":
            return await auth_private_token(
                request=request, private_token=data, pinned_user=pinned_user
            )
        logger.error(
            "[Authorization][%s] Denied: Unsupported authorization schema '%s'",
            _client_host(request),
            schema,
        )
    else:
        logger.error(
            "[Authorization][%s] Denied: Unsupported authorization header",
            _client_host(request),
        )
    return JSONResponse({"status": False}, status_code=401)


async def auth_authorization_basic(
    request: Request, data: str, *, pinned_user: str | None = None
) -> JSONResponse:
    """
    HTTP Basic authorization handler
    """
    remote_ip = _client_host(request)
    auth_data = codecs.decode(data.encode(), "base64").decode()
    if ":" not in auth_data:
        logger.error("[Authorization|Basic][%s] Denied: Malformed data", remote_ip)
        return JSONResponse({"status": False}, status_code=401)
    user, password = auth_data.split(":", 1)
    credentials = {"user": user, "password": password, "ip": remote_ip}
    user = authenticate(credentials)
    if user:
        if pinned_user and user != pinned_user:
            logger.error("[Authorization|Basic][%s] user doesn't match certificate", user)
            return JSONResponse({"status": False}, status_code=401)
        register_last_login(user)
        response = JSONResponse(
            {"status": True}, status_code=200, headers={"Remote-User": encode_user(user)}
        )
        set_jwt_cookie(response, user)
        return response
    logger.error("[Authorization|Basic][%s|%s] Denied: Authentication failed", user, remote_ip)
    return JSONResponse({"status": False}, status_code=401)


async def auth_authorization_bearer(
    request: Request, data: str, svc: LoginService, pinned_user: str | None = None
) -> JSONResponse:
    """
    HTTP Bearer autorization handler
    """
    if svc.is_revoked(data):
        return JSONResponse({"status": False}, status_code=401)
    try:
        user = get_user_from_jwt(data, audience="auth")
        if pinned_user and user != pinned_user:
            msg = "User doesn't match certificate"
            raise ValueError(msg)
    except ValueError:
        logger.error(
            "[Authorization|Bearer][%s] Denied: Authentication failed", _client_host(request)
        )
        return JSONResponse({"status": False}, status_code=401)
    return JSONResponse(
        {"status": True}, status_code=200, headers={"Remote-User": encode_user(user)}
    )


def is_pinhole(path: str) -> bool:
    """
    Check if path should be pinholed (allowed unconditionaly)
    """
    idx = path.find("?")
    if idx > 0:
        path = path[:idx]
    if path in PINHOLE_PATHS:
        return True
    return bool(
        path.startswith("/api/") and path.endswith("/openapi.json") and path.count("/") == 3
    )
