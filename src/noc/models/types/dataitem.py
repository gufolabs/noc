# ----------------------------------------------------------------------
# DataItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from pydantic import BaseModel


class DataItem(BaseModel):
    name: str
    value: str
    remote_system: str | None = None  # Reference to Resource Group
