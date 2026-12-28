# ---------------------------------------------------------------------
# Areas overlay -
# Displays area bounds
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.gis.overlays.base import OverlayHandler
from noc.models.area import Area


class AreasOverlay(OverlayHandler):
    def handle(self, bbox=None, **kwargs):
        r = {"type": "GeometryCollection", "geometries": []}

        for area in Area.objects.filter(is_active=True):
            r["geometries"].append(
                {
                    "type": "Polygon",
                    "coordinates": [
                        [
                            area.SW,
                            [area.NE[0], area.SW[1]],
                            area.NE,
                            [area.SW[0], area.NE[1]],
                            area.SW,
                        ]
                    ],
                }
            )
        return r
