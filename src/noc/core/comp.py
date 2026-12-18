# ----------------------------------------------------------------------
# Compatibility routines
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------


# NOC modules
from noc.core.typing import SupportsStr

DEFAULT_ENCODING = "utf-8"


def smart_bytes(s: bytes | str | SupportsStr, encoding: str = DEFAULT_ENCODING) -> bytes:
    """
    Convert strings to bytes when necessary
    """
    match s:
        case bytes():
            return s
        case str():
            return s.encode(encoding)
        case _:
            return str(s).encode(encoding)


def smart_text(
    s: str | bytes | SupportsStr, errors: str = "strict", encoding: str = DEFAULT_ENCODING
) -> str:
    """
    Convert bytes to string when necessary
    """
    match s:
        case str():
            return s
        case bytes():
            return s.decode(encoding, errors=errors)
        case _:
            return str(s)
