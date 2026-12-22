# ----------------------------------------------------------------------
# ModelCapsItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from pydantic import BaseModel

# NOC modules
from noc.models.types.capsitem import CapsItem


class ModelCapsItem(BaseModel):
    capability: str
    value: Any
    # Source name like "caps", "interface", "manual"
    source: str = "manual"
    scope: str | None = ""

    def __str__(self):
        return self.capability.name

    @classmethod
    def get_caps(cls, *args: list[CapsItem]) -> dict[str, Any]:
        """
        Consolidate capabilities list and return resulting dict of
        caps name -> caps value. First appearance of capability
        overrides later ones.
        """
        r: dict[str, Any] = {}
        for caps in args:
            for ci in caps:
                cn = ci.capability.name
                if cn in r:
                    continue
                r[cn] = ci.value
        return r

    def clean(self) -> None:
        if self.capability:
            self.value = self.capability.clean_value(self.value)
