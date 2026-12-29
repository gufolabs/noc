# ----------------------------------------------------------------------
# Base layout class
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------


# Python modules
from typing import Any


class LayoutBase:
    DEFAULT_LEVEL = 10

    def __init__(self, topology) -> None:
        self.topology = topology

    def get_layout(self) -> dict[str, Any]:
        """
        Returns a *pos* dict
        """
        return {}
