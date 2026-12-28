# ----------------------------------------------------------------------
# Consul client
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules

# Third-party modules
import consul.base
from consul.exceptions import Timeout

# NOC modules
from noc.config import config
from noc.core.http.aio import HttpClient

ConsulRepeatableCodes = {500, 503, 598, 599}
ConsulRepeatableErrors = Timeout


class ConsulHTTPClient(consul.base.HTTPClient):
    """
    asyncio version of consul http client
    """

    async def _request(self, callback, url, method: str = "GET", body: str | bytes | None = None):
        async with HttpClient(
            connect_timeout=config.consul.connect_timeout,
            timeout=config.consul.request_timeout,
            validate_cert=self.verify,
        ) as client:
            code, headers, body = await client.request(
                method,
                url,
                body=body.encode() if isinstance(body, str) else body,
            )

            if code in ConsulRepeatableCodes:
                raise Timeout
            return callback(consul.base.Response(code=code, headers=headers, body=body))

    def get(
        self,
        callback,
        path,
        params=None,
        headers: dict[str, str] | None = None,
        raw: bool = False,
    ):
        # raw=True keeps the body as bytes. Our HttpClient always returns the
        # response body as bytes, which works for both raw (e.g. snapshot)
        # and text/JSON payloads, so no extra handling is required.
        url = self.uri(path, params)
        return self._request(callback, url, method="GET")

    def put(
        self,
        callback,
        path,
        params=None,
        data: str | bytes = "",
        headers: dict[str, str] | None = None,
    ):
        url = self.uri(path, params)
        return self._request(callback, url, method="PUT", body=data)

    def delete(
        self,
        callback,
        path,
        params=None,
        data: str | bytes = "",
        headers: dict[str, str] | None = None,
    ):
        url = self.uri(path, params)
        return self._request(callback, url, method="DELETE", body=data or None)

    def post(
        self,
        callback,
        path,
        params=None,
        data: str | bytes = "",
        headers: dict[str, str] | None = None,
    ):
        url = self.uri(path, params)
        return self._request(callback, url, method="POST", body=data)

    def close(self) -> None: ...


class ConsulClient(consul.base.Consul):
    def http_connect(
        self, host: str, port: int, scheme, verify: bool | str = True, cert=None
    ) -> ConsulHTTPClient:
        return ConsulHTTPClient(host, port, scheme, verify=verify)
