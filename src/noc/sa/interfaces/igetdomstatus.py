# ---------------------------------------------------------------------
# IGetDOMStatus interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import InterfaceNameParameter
from .types import IfName


class GetDOMStatusItem(TypedDict, total=False):
    interface: Required[IfName]
    temp_c: NotRequired[float | None]
    voltage_v: NotRequired[float | None]
    current_ma: NotRequired[float | None]
    optical_rx_dbm: NotRequired[float | None]
    optical_tx_dbm: NotRequired[float | None]


class IGetDOMStatus(BaseInterface):
    """
    Get Digital Optical Monitoring status

    >>> IGetDOMStatus().clean_result([{"interface": "Gi 0/1",\
                                       "optical_tx_dbm": "-2.5",\
                                       "optical_rx_dbm": None}])
    [{'interface': 'Gi 0/1', 'optical_rx_dbm': None, 'optical_tx_dbm': -2.5}]
    """

    interface = InterfaceNameParameter(required=False)
    returns = list[GetDOMStatusItem]
    preview = "NOC.sa.managedobject.scripts.ShowDomStatus"
