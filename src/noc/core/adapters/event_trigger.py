# ---------------------------------------------------------------------
# IEventTrigger interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-20261The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import InstanceOfParameter


class IEventTrigger(BaseInterface):
    """Event-triggered script invocation."""

    event = InstanceOfParameter("ActiveEvent")
