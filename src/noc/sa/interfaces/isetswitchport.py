# ---------------------------------------------------------------------
# ISetSwitchport
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import (
    BooleanParameter,
    DictParameter,
    InterfaceNameParameter,
    ListOfParameter,
    StringParameter,
    VLANIDParameter,
)


class SetSwitchport(TypedDict, total=False):
    status: Required[bool]
    message: NotRequired[str]
    log: NotRequired[str]


class ISetSwitchport(BaseInterface):
    # Port configuration
    configs = ListOfParameter(
        element=DictParameter(
            attrs={
                # Interface name
                "interface": InterfaceNameParameter(),
                # Port admin status: True - up, False - down
                "status": BooleanParameter(default=False),
                # Port description
                "description": StringParameter(required=False),
                # Untagged VLAN id
                "untagged": VLANIDParameter(required=False),
                # Tagged VLANS
                "tagged": ListOfParameter(element=VLANIDParameter(), default=[]),
                # STP edge port
                "edge_port": BooleanParameter(default=True),
            }
        )
    )
    # Raise error if interface is not switchport
    protect_switchport = BooleanParameter(default=True)
    # Raise error when changing existing port type (tagged <-> untagged)
    protect_type = BooleanParameter(default=True)
    # Do not actually apply changes, just return them in "log"
    debug = BooleanParameter(default=False)

    returns = SetSwitchport
