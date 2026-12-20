# ---------------------------------------------------------------------
# Routing Policy Specification Language (RFC2622) routines
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from collections.abc import Iterable

RPLS_IDENT = 20


def rpsl_format(rpsl: str | Iterable[str], ident: int | None = None) -> str:
    """
    Idents RPSL by aligning left side of values
    Emply strings and strings without ':' are silently dropped

    Examples:
        rpsl_format("key1: value1\nkey2: value2\n\nto drop\n", 7)
        -> "key1:  value1\nkey2:  value2\n"
    """
    if ident is None:
        ident = RPLS_IDENT
    out = []
    if isinstance(rpsl, str):
        rpsl = rpsl.split("\n")
    for l in [x for x in rpsl if ":" in x]:
        k, v = l.split(":", 1)
        out.append(f"{k.strip() + ':':<{ident}}{v.strip()}")
    return "\n".join(out) + "\n"


def rpsl_multiple(key: str, value: str | None) -> list[str]:
    if not value:
        return []
    mask = f"{key}: %s"
    return [mask % x for x in value.split("\n")]
