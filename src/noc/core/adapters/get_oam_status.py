# ---------------------------------------------------------------------
# IGetOAMStatus interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Any, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import MAC, IfName


class OamCap(StrEnum):
    """Ethernet OAM (LFCM) capabilities.

    Attributes:
        L: link events
        R: remote loopback
        U: unidirectional mode
        V: variable requests
    """

    L = "L"
    R = "R"
    U = "U"
    V = "V"


class GetOAMStatusItem(TypedDict):
    """OAM (link fault management) status for an interface.

    Attributes:
        interface: local interface
        remote_mac: remote (peer) OAM MAC address
        caps: supported OAM capabilities (OamCap)
    """

    interface: Required[IfName]
    remote_mac: Required[MAC]
    caps: Required[list[OamCap]]


class IGetOAMStatus(BaseInterface):
    """Ethernet OAM (link fault management) status."""

    returns = list[GetOAMStatusItem]


class BaseGetOAMStatus[Q: BaseProfile = BaseProfile](BaseScript[list[GetOAMStatusItem], Q]):
    """Get Ethernet OAM (Link Fault Management) status.

    Result is a list of interfaces with the peer OAM MAC address
    and supported OAM capabilities. Discovery uses the peer MAC
    ("L" capability) to build physical topology links.
    """

    def execute(self, **kwargs: Any) -> list[GetOAMStatusItem]:
        return super().execute(**kwargs)

    def execute_cli(self, **kwargs: Any) -> list[GetOAMStatusItem]:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetOAMStatus
