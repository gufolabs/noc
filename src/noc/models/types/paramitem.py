# ----------------------------------------------------------------------
# ParamItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from pydantic import BaseModel


class ParamItem(BaseModel):
    name: str
    model_id: str | None = None
    schema: Any | None = None
    # Schema

    def clean(self, value) -> Any:
        """
        Validate parma

        Args:
            value: Validate Param
        """
        return value
