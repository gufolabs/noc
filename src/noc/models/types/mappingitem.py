# ----------------------------------------------------------------------
# MappingItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from pydantic import BaseModel


class MappingItem(BaseModel):
    """source priority: m - manual, e - etl, o - other"""

    remote_system: str
    remote_id: str
    sources: str = "o"
