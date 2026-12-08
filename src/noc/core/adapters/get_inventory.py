# ---------------------------------------------------------------------
# IGetInventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated, Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import Convert, Labels, Re, defaults
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import OID, Discriminator


class GetInventoryCrossing(TypedDict, total=False):
    """Optical power crossing (budget) record.

    Attributes:
        input: input (receive) value
        input_discriminator: input value discriminator (units/scale)
        output: output (transmit) value
        output_discriminator: output value discriminator (units/scale)
        gain: crossing gain
    """

    input: Required[str]
    input_discriminator: NotRequired[Discriminator]
    output: Required[str]
    output_discriminator: NotRequired[Discriminator]
    gain: Required[Annotated[float, defaults(gain=1)]]


class GetInventorySensors(TypedDict, total=False):
    """Hardware sensor record.

    Attributes:
        name: sensor name
        status: sensor is OK
        description: sensor description
        labels: sensor labels (temperature, voltage, etc.)
        measurement: measurement type
        snmp_oid: SNMP OID of the sensor
        ipmi_id: IPMI sensor ID
    """

    name: Required[str]
    status: Required[Annotated[bool, defaults(status=True)]]
    description: NotRequired[str]
    labels: NotRequired[Annotated[list[str], Labels()]]
    measurement: Required[Annotated[str, defaults(measurement="Scalar")]]
    snmp_oid: NotRequired[OID]
    ipmi_id: NotRequired[str]


class GetInventoryData(TypedDict, total=False):
    """Free-form module data record.

    Attributes:
        interface: interface the data belongs to
        attr: attribute name
        value: attribute value
        slot: slot name
    """

    interface: Required[str]
    attr: Required[str]
    value: Required[str]
    slot: NotRequired[str]


class GetInventoryParamDataScopes(TypedDict, total=False):
    """Module parameter value per scope.

    Attributes:
        scope: scope name
        value: parameter value in the scope
    """

    scope: Required[str]
    value: NotRequired[str]


class GetInventoryParamData(TypedDict, total=False):
    """Module parameter record.

    Attributes:
        param: parameter name
        value: parameter value
        scopes: values per scope
        measurement: measurement (units)
    """

    param: Required[str]
    value: Required[str]
    scopes: Required[list[GetInventoryParamDataScopes]]
    measurement: NotRequired[str]


class GetInventory(TypedDict, total=False):
    """Hardware inventory module (card/slot) record.

    Attributes:
        type: module type
        number: slot/position number
        builtin: built-in module (not pluggable)
        vendor: module vendor
        part_no: part number(s)
        revision: hardware revision
        serial: serial number
        mfg_date: manufacturing date (YYYY-MM-DD)
        description: module description
        mode: module mode
        crossing: optical power crossing records
        sensors: hardware sensors
        data: free-form module data
        param_data: module parameters
    """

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
    """Hardware inventory."""

    returns = list[GetInventory]
    preview = "NOC.sa.managedobject.scripts.ShowInventory"


class BaseGetInventory[Q: BaseProfile = BaseProfile](BaseScript[list[GetInventory], Q]):
    """Get hardware inventory: modules/cards in slots.

    Result is a list of inventory modules with identification data
    (part number, serial, revision), sensors and free-form data.
    Discovery syncs the HardwareInventory CMDB from the result.
    """

    def execute(self, **kwargs: Any) -> list[GetInventory]:
        return super().execute(**kwargs)

    interface = IGetInventory
