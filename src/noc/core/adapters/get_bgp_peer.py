# ---------------------------------------------------------------------
# IGetBGPPeer
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Annotated, Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import defaults
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import ASN, IP, RD, IfName


class BgpPeerType(StrEnum):
    """BGP peer session types.

    Attributes:
        INTERNAL: iBGP (internal, same AS)
        EXTERNAL: eBGP (external, different AS)
    """

    INTERNAL = "internal"
    EXTERNAL = "external"


class GetBGPPeerPeers(TypedDict, total=False):
    """BGP peer (session) configuration.

    Attributes:
        type: session type (BgpPeerType)
        local_as: local AS number
        remote_address: peer address
        remote_as: peer AS number (for eBGP)
        local_address: local (source) address
        local_interface: local interface
        disabled: administratively disabled
        import_filter: import route-map/filter name
        export_filter: export route-map/filter name
    """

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
    """Script result: BGP peers of a forwarding instance.

    Attributes:
        virtual_router: name of the forwarding instance (VRF)
        router_id: BGP router ID
        peers: list of BGP peer configurations
    """

    virtual_router: NotRequired[str]
    router_id: NotRequired[RD]
    peers: Required[list[GetBGPPeerPeers]]


class IGetBGPPeer(BaseInterface):
    """BGP peer (session) records."""

    returns = list[GetBGPPeer]


class BaseGetBGPPeer[Q: BaseProfile = BaseProfile](BaseScript[list[GetBGPPeer], Q]):
    """Get BGP peer configuration.

    Result is a list of forwarding instances with their BGP peer
    sessions (local/remote AS, filters).
    """

    def execute(self, **kwargs: Any) -> list[GetBGPPeer]:
        return super().execute(**kwargs)

    interface = IGetBGPPeer
