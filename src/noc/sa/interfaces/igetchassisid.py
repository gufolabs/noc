# ---------------------------------------------------------------------
# IGetChassisID
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated, NotRequired, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import Convert

from .base import MACAddressParameter
from .types import MAC


class GetChassisID(TypedDict, total=False):
    first_chassis_mac: NotRequired[MAC]
    last_chassis_mac: NotRequired[MAC]


class IGetChassisID(BaseInterface):
    returns = Annotated[list[GetChassisID], Convert()]
    preview = "NOC.sa.managedobject.scripts.ShowChassisID"


# MACAddressParameter is re-exported: imported by adapters
__all__ = ["IGetChassisID", "MACAddressParameter"]
