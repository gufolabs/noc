# ---------------------------------------------------------------------
# IDispositionCondition
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import InstanceOfParameter, StringParameter


class IDispositionCondition(BaseInterface):
    rule_name = StringParameter()
    event = InstanceOfParameter("ActiveEvent")
    returns = bool
