# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import (
    DictListParameter,
    StringListParameter,
    StringParameter,
    VLANIDParameter,
)
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import VLANID


class SyncVlans(TypedDict):
    """VLAN sync result.

    Attributes:
        created: list of created VLAN IDs
        removed: list of removed VLAN IDs
    """

    created: Required[list[VLANID]]
    removed: Required[list[VLANID]]


class ISyncVlans(BaseInterface):
    """VLAN synchronization."""

    vlans = DictListParameter(
        attrs={"vlan_id": VLANIDParameter(), "name": StringParameter(required=False)}
    )
    tagged_ports = StringListParameter(default=[])
    returns = SyncVlans


class BaseSyncVlans[Q: BaseProfile = BaseProfile](BaseScript[SyncVlans, Q]):
    """Sync (add/remove) VLANs on the device.

    Result contains the lists of created and removed VLAN IDs.
    """

    def execute(
        self, *, vlans: list[dict[str, Any]], tagged_ports: list[str] | None = None, **kwargs: Any
    ) -> SyncVlans:
        return super().execute(vlans=vlans, tagged_ports=tagged_ports, **kwargs)

    interface = ISyncVlans
