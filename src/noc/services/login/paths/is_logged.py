# ----------------------------------------------------------------------
# /api/login/is_logged/ path
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from contextlib import suppress
from typing import Annotated

# Third-party modules
import jwt
from fastapi import APIRouter, Cookie
from fastapi.responses import JSONResponse
from jwt import InvalidTokenError

# NOC modules
from noc.config import config

router = APIRouter()


@router.get("/api/login/is_logged/", tags=["login", "ext-ui"])
async def is_logged(
    jwt_cookie: Annotated[str | None, Cookie(alias=config.login.jwt_cookie_name)] = None,
) -> JSONResponse:
    """
    Check if user is logged
    """
    result = False
    if jwt_cookie:
        with suppress(InvalidTokenError):
            token = jwt.decode(
                jwt_cookie,
                config.secret_key,
                algorithms=[config.login.jwt_algorithm],
                audience="auth",
            )
            result = isinstance(token, dict) and "sub" in token
    return JSONResponse(result, status_code=200)
