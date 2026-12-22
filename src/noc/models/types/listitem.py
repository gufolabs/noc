# ----------------------------------------------------------------------
# ListItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import NamedTuple


class ListItem(NamedTuple):
    from_mac: str
    to_mac: str
    is_duplicated: bool
    is_ignored: bool
