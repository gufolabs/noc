# ---------------------------------------------------------------------
# ISetSwitchport
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import (
    BooleanParameter,
    DictParameter,
    InterfaceNameParameter,
    ListOfParameter,
    StringParameter,
    VLANIDParameter,
)
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class SetSwitchport(TypedDict, total=False):
    """Switchport configuration result.

    Attributes:
        status: configuration was applied successfully
        message: result message (error on failure)
        log: applied/required changes log
    """

    status: Required[bool]
    message: NotRequired[str]
    log: NotRequired[str]


class ISetSwitchport(BaseInterface):
    """Switchport configuration."""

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


class BaseSetSwitchport[Q: BaseProfile = BaseProfile](BaseScript[SetSwitchport, Q]):
    """Set (configure) switchports: VLAN tagging, STP edge, status.

    Result contains the success flag, message and the changes log.
    """

    def execute(
        self,
        *,
        configs: list[dict[str, Any]],
        protect_switchport: bool | None = None,
        protect_type: bool | None = None,
        debug: bool | None = None,
        **kwargs: Any,
    ) -> SetSwitchport:
        return super().execute(
            configs=configs,
            protect_switchport=protect_switchport,
            protect_type=protect_type,
            debug=debug,
            **kwargs,
        )

    interface = ISetSwitchport
