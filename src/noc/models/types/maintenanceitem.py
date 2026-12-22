# ----------------------------------------------------------------------
# MaintenanceItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt

# Third-party modules
from pydantic import BaseModel


class MaintenanceItem(BaseModel):
    start: dt.datetime
    # Time pattern when maintenance is active
    # None - active all the time
    time_pattern: int | None = None
    stop: dt.datetime | None = None
