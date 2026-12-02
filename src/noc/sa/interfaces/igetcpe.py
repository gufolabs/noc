# ---------------------------------------------------------------------
# IGetCPE - interface to query ARP cache
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Annotated, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import NoBin, defaults

from .types import MAC, IfName, IPv4


class CpeState(StrEnum):
    """CPE operational states"""

    ACTIVE = "active"
    INACTIVE = "inactive"
    APPROVAL = "approval"
    FIRMWARE = "firmware"
    PROVISIONING = "provisioning"
    OTHER = "other"


class CpeType(StrEnum):
    """CPE equipment types"""

    AP = "ap"
    DSL = "dsl"
    ONT = "ont"
    DOCSIS = "docsis"
    OTHER = "other"


class GetCPE(TypedDict, total=False):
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
    """
    * id - local CPE id (used for management commands)
    * global_id -- global CPE id, used for inter-controller movement tracking
    * name -- symbolic CPE name
    * status -- CPE status
        * active -- cpe is active (default)
        * inactive -- cpe is inactive (but remembered)
        * approval -- waiting for approval
        * firmware -- upgrading firmware
        * provisioning -- provisioning
        * other -- other status
    * type - CPE type
        * ap - WiFi AP
        * dsl - DSL modem
        * ont - PON ONT
        * docsis - DOCSIS cable modem
        * other - all other typesu8
    * site - WiFi based shard
    * interface - controller's physical interface leading to CPE
    * vendor - CPE vendor
    * model - CPE model
    * version - CPE os version
    * revision - CPE hardware version
    * serial - CPE serial number
    * ip - CPE IP
    * mac - CPE mac
    * modulation - Modulation used
    * description - CPE description string
    * location - CPE location string
    * distance - Calculated distance in meters
    """

    returns = list[GetCPE]
