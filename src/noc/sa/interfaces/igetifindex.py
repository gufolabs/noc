# ---------------------------------------------------------------------
# IGetIfIndex - Get ifIndex by interface name
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import InterfaceNameParameter


class IGetIfIndex(BaseInterface):
    interface = InterfaceNameParameter()
    returns = int | None
