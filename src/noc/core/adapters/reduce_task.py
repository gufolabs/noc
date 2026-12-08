# ---------------------------------------------------------------------
# IReduceTask interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC Modules
# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import InstanceOfParameter


class IReduceTask(BaseInterface):
    """Task reduction (aggregation)."""

    task = InstanceOfParameter("ReduceTask")
