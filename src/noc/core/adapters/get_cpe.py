# ---------------------------------------------------------------------
# IGetCPE - interface to query ARP cache
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Annotated, Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import NoBin, defaults
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import MAC, IfName, IPv4


class CpeState(StrEnum):
    """CPE operational states.

    Attributes:
        ACTIVE: CPE is active
        INACTIVE: CPE is inactive (but remembered)
        APPROVAL: waiting for approval
        FIRMWARE: upgrading firmware
        PROVISIONING: provisioning in progress
        OTHER: other status
    """

    ACTIVE = "active"
    INACTIVE = "inactive"
    APPROVAL = "approval"
    FIRMWARE = "firmware"
    PROVISIONING = "provisioning"
    OTHER = "other"


class CpeType(StrEnum):
    """CPE equipment types.

    Attributes:
        AP: WiFi access point
        DSL: DSL modem
        ONT: PON ONT
        DOCSIS: DOCSIS cable modem
        OTHER: all other types
    """

    AP = "ap"
    DSL = "dsl"
    ONT = "ont"
    DOCSIS = "docsis"
    OTHER = "other"


class GetCPE(TypedDict, total=False):
    """CPE (customer premises equipment) record.

    Attributes:
        id: local CPE ID (used for management commands)
        global_id: global CPE ID (used for inter-controller movement tracking)
        name: symbolic CPE name
        status: CPE status (CpeState)
        type: CPE equipment type (CpeType)
        site: WiFi based shard
        interface: controller's physical interface leading to the CPE
        vendor: CPE vendor
        model: CPE model
        version: CPE OS version
        revision: CPE hardware version
        serial: CPE serial number
        ip: CPE IP address
        mac: CPE MAC address
        modulation: modulation used
        description: CPE description string
        location: CPE location string
        distance: calculated distance in meters
    """

    id: Required[str]
    global_id: Required[Annotated[MAC, NoBin()] | str]
    name: NotRequired[str]
    status: Required[Annotated[CpeState, defaults(status="active")]]
    type: Required[CpeType]
    site: NotRequired[str]
    interface: NotRequired[IfName]
    vendor: NotRequired[str]
    model: NotRequired[str]
    version: NotRequired[str]
    revision: NotRequired[str]
    serial: NotRequired[str]
    ip: NotRequired[IPv4]
    mac: NotRequired[MAC]
    modulation: NotRequired[str]
    description: NotRequired[str]
    location: NotRequired[str]
    distance: NotRequired[int]


class IGetCPE(BaseInterface):
    """CPE (customer premises equipment) records"""

    returns = list[GetCPE]


class BaseGetCPE[Q: BaseProfile = BaseProfile](BaseScript[list[GetCPE], Q]):
    """Get CPE (customer premises equipment) records.

    Result is a list of CPEs connected to the controller (ONTs,
    cable modems, WiFi APs, DSL modems) with identification data.
    Discovery syncs the CPE CMDB (inv.Cpe) from the result.
    """

    def execute(self, **kwargs: Any) -> list[GetCPE] | None:
        return super().execute(**kwargs)

    def execute_cli(self, **kwargs: Any) -> list[GetCPE] | None:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    def execute_snmp(self, **kwargs: Any) -> list[GetCPE] | None:
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetCPE
