# ----------------------------------------------------------------------
# CapsItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from pydantic import BaseModel


class CapsItem(BaseModel):
    capabilities: dict[str, Any]
    remote_system: str | None = None  # Scope

    def __str__(self) -> str:
        if not self.remote_system:
            return f"{self.capabilities}"
        return f"[{self.remote_system}]{self.capabilities}"
