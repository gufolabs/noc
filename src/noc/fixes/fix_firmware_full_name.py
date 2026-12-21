# ----------------------------------------------------------------------
# Fix Firmware.full_name
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.models.firmware import Firmware


def fix() -> None:
    for fw in Firmware.objects.all():
        fw.save()
