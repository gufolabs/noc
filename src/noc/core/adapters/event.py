# ---------------------------------------------------------------------
# IEvent interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import InstanceOfParameter


class IEvent(BaseInterface):
    """Script-generated event."""

    event = InstanceOfParameter("Event")
