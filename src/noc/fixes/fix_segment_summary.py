# ---------------------------------------------------------------------
# Update segment summary
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.inv.models.networksegment import NetworkSegment


def fix() -> None:
    for ns in NetworkSegment.objects.all():
        NetworkSegment.update_summary(ns)
