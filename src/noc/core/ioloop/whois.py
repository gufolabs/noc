# ----------------------------------------------------------------------
# Whois client
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import asyncio
import logging
import socket

# NOC modules
from noc.core.ioloop.util import run_sync
from noc.core.validators import is_fqdn

DEFAULT_WHOIS_SERVER = "whois.ripe.net"
DEFAULT_WHOIS_PORT = 43

logger = logging.getLogger(__name__)

FIELDS_MAP = {
    "domain name": "domain",
    "name server": "nserver",
    "creation date": "created",
    "registry expiry date": "paid-till",
}


def parse_response(data: str) -> list[tuple[str, str]]:
    """Parse whois response

    Returns:
        Result of parse whois response.
    """
    r = []
    for line in data.splitlines():
        line = line.strip()
        if line.startswith(">>>"):
            break
        if not line.startswith("%") and ":" in line:
            k, v = line.split(":", 1)
            k = k.strip().lower()
            k = FIELDS_MAP.get(k, k)
            r.append((k, v.strip()))
    return r


async def send_whois_request(host: str, port: int, query: bytes) -> bytes:
    """Sending a TCP request to the whois server

    Args:
        host: Whois server
        port: Port
        query: Domain name to search
    Returns:
        Query result
    """
    reader, writer = await asyncio.open_connection(host, port)
    writer.write(query)
    await writer.drain()
    response = b""
    while True:
        data = await reader.read(3072)
        if not data:
            break
        response += data
    writer.close()
    await writer.wait_closed()
    return response


async def whois_async(query: str, fields: set[str] | None = None) -> list[tuple[str, str]] | None:
    """
    Perform whois request

    Args:
        query: Domain name to search
        fields: Optional set of fields to return
    Returns:
        List of (field, value) tuples, or None on lookup failure.
    """
    logger.debug("whois %s", query)
    # Get appropriate whois server
    if is_fqdn(query):
        # Use TLD.whois-servers.net for domain lookup
        tld = query.rsplit(".", maxsplit=1)[-1]
        server = f"{tld}.whois-servers.net"
    else:
        server = DEFAULT_WHOIS_SERVER
    # Perform query
    try:
        resp = await send_whois_request(
            host=server, port=DEFAULT_WHOIS_PORT, query=query.encode() + b"\r\n"
        )
    except socket.gaierror as e:
        logger.error("Cannot resolve host %s: %s", server, e)
        return None
    data = parse_response(resp.decode())
    if fields:
        return [(k, v) for k, v in data if k in fields]
    return data


def whois(query: str, fields: set[str] | None = None) -> list[tuple[str, str]] | None:
    return run_sync(whois_async(query, fields))
