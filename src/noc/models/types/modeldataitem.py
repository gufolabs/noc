# ---------------------------------------------------------------------
# ModelDataItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from pydantic import BaseModel


class ModelDataItem(BaseModel):
    name: str
    value: Any
    source: str = "manual"

    def __str__(self) -> str:
        return f"{self.name}: {self.value}"
