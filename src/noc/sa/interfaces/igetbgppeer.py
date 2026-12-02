# ---------------------------------------------------------------------
# IGetBGPPeer
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Annotated, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import defaults

from .types import ASN, IP, RD, IfName


class BgpPeerType(StrEnum):
    """BGP peer session types"""

    INTERNAL = "internal"
    EXTERNAL = "external"


class GetBGPPeerPeers(TypedDict, total=False):
    type: Required[Annotated[BgpPeerType, defaults(type="internal")]]
    local_as: Required[ASN]
    remote_address: Required[IP]
    remote_as: NotRequired[ASN]
    local_address: NotRequired[IP]
    local_interface: NotRequired[IfName]
    disabled: Required[Annotated[bool, defaults(disabled=False)]]
    import_filter: NotRequired[str]
    export_filter: NotRequired[str]


class GetBGPPeer(TypedDict, total=False):
    # Name of the forwarding instance
    virtual_router: NotRequired[str]
    router_id: NotRequired[RD]
    peers: Required[list[GetBGPPeerPeers]]


class IGetBGPPeer(BaseInterface):
    returns = list[GetBGPPeer]
