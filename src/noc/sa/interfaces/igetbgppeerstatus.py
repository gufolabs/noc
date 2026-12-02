# ---------------------------------------------------------------------
# IGetBGPPeerStatus interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated, NotRequired, Required, TypedDict

# NOC modules
from noc.core.bgp import BGPState
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import Enum, defaults

from .base import DictListParameter, IPParameter
from .types import IP


class GetBGPPeerStatus(TypedDict, total=False):
    neighbor: Required[IP]
    admin_status: Required[Annotated[bool, defaults(admin_status=True)]]
    status: Required[Annotated[int, Enum(BGPState)]]
    table_version: NotRequired[int]
    status_duration: NotRequired[int]
    last_error: NotRequired[str]


class IGetBGPPeerStatus(BaseInterface):
    """

    * neighbor - association identifier (IP Address)
    * admin_state - The desired state of the BGP connection:
        * start - True
        * stop - False
    * status - BGP peer connection state. one of:
        * idle(1)
        * connect(2)
        * active(3)
        * opensent(4)
        * openconfirm(5)
        * established(6)
    * table_version -
    * status_duration - time (in seconds) from status is set
    """

    peers = DictListParameter(
        attrs={"peer": IPParameter(required=True)},
        required=False,
    )
    returns = list[GetBGPPeerStatus]
