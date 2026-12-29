# ---------------------------------------------------------------------
# GIS Overlay Plugins
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# Python modules
from typing import Any


class OverlayHandler:
    def __init__(self, **config) -> None:
        """
        Overlay configuration will be passed
        """

    def handle(self, bbox=None, **kwargs) -> list[dict[str, Any]]:
        """
        Re
        Returns:
            GeoJSON data
        """
        return []
