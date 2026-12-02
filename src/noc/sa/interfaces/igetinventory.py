# ---------------------------------------------------------------------
# IGetInventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import Convert, Labels, Re, defaults

from .types import OID, Discriminator


class GetInventoryCrossing(TypedDict, total=False):
    input: Required[str]
    input_discriminator: NotRequired[Discriminator]
    output: Required[str]
    output_discriminator: NotRequired[Discriminator]
    gain: Required[Annotated[float, defaults(gain=1)]]


class GetInventorySensors(TypedDict, total=False):
    name: Required[str]
    status: Required[Annotated[bool, defaults(status=True)]]
    description: NotRequired[str]
    labels: NotRequired[Annotated[list[str], Labels()]]
    measurement: Required[Annotated[str, defaults(measurement="Scalar")]]
    snmp_oid: NotRequired[OID]
    ipmi_id: NotRequired[str]


class GetInventoryData(TypedDict, total=False):
    interface: Required[str]
    attr: Required[str]
    value: Required[str]
    slot: NotRequired[str]


class GetInventoryParamDataScopes(TypedDict, total=False):
    scope: Required[str]
    value: NotRequired[str]


class GetInventoryParamData(TypedDict, total=False):
    param: Required[str]
    value: Required[str]
    scopes: Required[list[GetInventoryParamDataScopes]]
    measurement: NotRequired[str]


class GetInventory(TypedDict, total=False):
    type: NotRequired[str]
    number: NotRequired[str]
    builtin: Required[Annotated[bool, defaults(builtin=False)]]
    vendor: Required[str]
    part_no: Required[Annotated[list[str], Convert()]]
    revision: NotRequired[str]
    serial: NotRequired[str]
    mfg_date: NotRequired[Annotated[str, Re("^\\d{4}-\\d{2}-\\d{2}$")]]
    description: NotRequired[str]
    mode: NotRequired[str]
    crossing: NotRequired[list[GetInventoryCrossing]]
    sensors: NotRequired[list[GetInventorySensors]]
    data: NotRequired[list[GetInventoryData]]
    param_data: NotRequired[list[GetInventoryParamData]]


class IGetInventory(BaseInterface):
    returns = list[GetInventory]
    preview = "NOC.sa.managedobject.scripts.ShowInventory"
