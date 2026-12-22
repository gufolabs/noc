# ---------------------------------------------------------------------
# ConnectionData
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from dataclasses import dataclass
from typing import Any

from ..protocol import ProtocolVariant


@dataclass(frozen=True)
class ConnectionData:
    name: str
    protocols: list[ProtocolVariant]
    data: dict[str, Any]
    cross: str | None = None
    group: str | None = None
    interface_name: str | None = None
