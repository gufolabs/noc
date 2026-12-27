# ---------------------------------------------------------------------
# IGetCopperTDRDiag interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import InterfaceNameParameter
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import IfName


class TdrStatus(StrEnum):
    """Copper TDR diagnostic statuses.

    Attributes:
        T: terminated (normal)
        O: open (open circuit)
        S: short (short circuit)
        N: no result
    """

    T = "T"
    O = "O"
    S = "S"
    N = "N"


class GetCopperTDRDiagItemItem(TypedDict, total=False):
    """Copper TDR diagnostic result for a cable pair.

    Attributes:
        pair: pair number
        status: diagnostic status (TdrStatus)
        distance_cm: distance to the fault/termination in centimeters
        variance_cm: measurement variance in centimeters
    """

    pair: Required[int]
    status: Required[TdrStatus]
    distance_cm: Required[int]
    variance_cm: NotRequired[int]


class GetCopperTDRDiagItem(TypedDict):
    """Copper TDR diagnostic results for an interface.

    Attributes:
        interface: interface name
        pairs: per-pair diagnostic results
    """

    interface: Required[IfName]
    pairs: Required[list[GetCopperTDRDiagItemItem]]


class IGetCopperTDRDiag(BaseInterface):
    """
    Get copper cable TDR diagnostic results

    Examples:
        data = [
            {"interface": "Gi 0/1", "pairs": [
                {"pair": 1, "status": "T", "distance_cm": 600},
                {"pair": 2, "status": "T", "distance_cm": 600},
                {"pair": 3, "status": "T", "distance_cm": 600},
                {"pair": 4, "status": "T", "distance_cm": 600},
            ]},
            {"interface": "Gi 0/2", "pairs": [
                {"pair": 1, "status": "T", "distance_cm": 600, "variance_cm": 200},
                {"pair": 2, "status": "S", "distance_cm": 300, "variance_cm": "200"},
                {"pair": 3, "status": "O", "distance_cm": 0},
                {"pair": 4, "status": "O", "distance_cm": 0},
            ]},
        ]
        IGetCopperTDRDiag().clean_result(data)
        -> [{"interface": "Gi 0/1", "pairs": [
            {"pair": 1, "status": "T", "distance_cm": 600},
            {"pair": 2, "status": "T", "distance_cm": 600},
            {"pair": 3, "status": "T", "distance_cm": 600},
            {"pair": 4, "status": "T", "distance_cm": 600},
        ]},
        {"interface": "Gi 0/2", "pairs": [
            {"pair": 1, "status": "T", "distance_cm": 600, "variance_cm": 200},
            {"pair": 2, "status": "S", "distance_cm": 300, "variance_cm": 200},
            {"pair": 3, "status": "O", "distance_cm": 0},
            {"pair": 4, "status": "O", "distance_cm": 0},
        ]}]
    """

    interface = InterfaceNameParameter(required=False)
    returns = list[GetCopperTDRDiagItem]


class BaseGetCopperTDRDiag[Q: BaseProfile = BaseProfile](BaseScript[list[GetCopperTDRDiagItem], Q]):
    """Get copper cable TDR (Time Domain Reflectometer) diagnostic results.

    Result is a list of interfaces with per-pair cable test results
    (open/short/terminated, distance to the fault).
    """

    def execute(self, *, interface: str | None = None, **kwargs: Any) -> list[GetCopperTDRDiagItem]:
        return super().execute(interface=interface, **kwargs)

    def execute_cli(
        self, *, interface: str | None = None, **kwargs: Any
    ) -> list[GetCopperTDRDiagItem]:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetCopperTDRDiag
