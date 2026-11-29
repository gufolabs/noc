# ----------------------------------------------------------------------
#  GridVCS object revision
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import NamedTuple


class Revision(NamedTuple):
    id: str
    ts: str
    ft: str
    compress: str | None
    length: int
