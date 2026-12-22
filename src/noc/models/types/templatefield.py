# ----------------------------------------------------------------------
# TemplateField
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from pydantic import BaseModel


class TemplateField(BaseModel):
    id: str
    label: str
    type: str = "string"
    is_tree: bool = False
    model_id: str | None = None
    choices: list[Any] | None = None
    rest_url: str | None = None
