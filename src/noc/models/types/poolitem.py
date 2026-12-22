# ---------------------------------------------------------------------
# PoolItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from pydantic import BaseModel


class PoolItem(BaseModel):
    pool: Any
    ip_filter: str | None = None
