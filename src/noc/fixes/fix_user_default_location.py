# ---------------------------------------------------------------------
# Update segment redundancy
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.config import config
from noc.models.user import User


def fix() -> None:
    for up in User.objects.filter():
        up.heatmap_lat = config.web.heatmap_lat
        up.heatmap_lon = config.web.heatmap_lon
        up.heatmap_zoom = config.web.heatmap_zoom
        up.save()
