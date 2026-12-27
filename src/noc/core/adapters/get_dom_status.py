# ---------------------------------------------------------------------
# IGetDOMStatus interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import InterfaceNameParameter
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import IfName


class GetDOMStatusItem(TypedDict, total=False):
    """DOM (Digital Optical Monitoring) status for an interface.

    Attributes:
        interface: interface name
        temp_c: temperature in degrees Celsius
        voltage_v: supply voltage in volts
        current_ma: supply current in milliamperes
        optical_rx_dbm: received optical power in dBm
        optical_tx_dbm: transmitted optical power in dBm
    """

    interface: Required[IfName]
    temp_c: NotRequired[float | None]
    voltage_v: NotRequired[float | None]
    current_ma: NotRequired[float | None]
    optical_rx_dbm: NotRequired[float | None]
    optical_tx_dbm: NotRequired[float | None]


class IGetDOMStatus(BaseInterface):
    """
    Get Digital Optical Monitoring status

    Examples:
        data = [{"interface": "Gi 0/1", "optical_tx_dbm": "-2.5",
                 "optical_rx_dbm": None}]
        IGetDOMStatus().clean_result(data)
        -> [{"interface": "Gi 0/1", "optical_tx_dbm": -2.5}]
    """

    interface = InterfaceNameParameter(required=False)
    returns = list[GetDOMStatusItem]
    preview = "NOC.sa.managedobject.scripts.ShowDomStatus"


class BaseGetDOMStatus[Q: BaseProfile = BaseProfile](BaseScript[list[GetDOMStatusItem], Q]):
    """Get DOM (Digital Optical Monitoring) status.

    Result is a list of optical interfaces with their transceiver
    parameters (temperature, voltage, current, rx/tx power).
    Supports the "interface" filter.
    """

    def execute(self, *, interface: str | None = None, **kwargs: Any) -> list[GetDOMStatusItem]:
        return super().execute(interface=interface, **kwargs)

    def execute_cli(self, *, interface: str | None = None, **kwargs: Any) -> list[GetDOMStatusItem]:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    def execute_snmp(
        self, *, interface: str | None = None, **kwargs: Any
    ) -> list[GetDOMStatusItem]:
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetDOMStatus
