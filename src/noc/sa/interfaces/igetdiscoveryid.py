# ---------------------------------------------------------------------
# IGetDiscoveryID
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated, NotRequired, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import Convert

from .types import IP, MAC


class GetDiscoveryIDChassisMac(TypedDict, total=False):
    first_chassis_mac: NotRequired[MAC]
    last_chassis_mac: NotRequired[MAC]


class GetDiscoveryID(TypedDict, total=False):
    chassis_mac: NotRequired[Annotated[list[GetDiscoveryIDChassisMac], Convert()]]
    hostname: NotRequired[str]
    router_id: NotRequired[IP]


class IGetDiscoveryID(BaseInterface):
    returns = GetDiscoveryID
