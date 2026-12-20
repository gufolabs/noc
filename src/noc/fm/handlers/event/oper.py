# ---------------------------------------------------------------------
# Managed Object operations
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------


def reboot(event, managed_object) -> None:
    """
    Reload managed object
    """
    if not managed_object:
        return
    managed_object.scripts.reboot()
