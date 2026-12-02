# ---------------------------------------------------------------------
# IGetCopperTDRDiag interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import InterfaceNameParameter
from .types import IfName


class TdrStatus(StrEnum):
    """Copper TDR diagnostic statuses"""

    T = "T"
    O = "O"
    S = "S"
    N = "N"


class GetCopperTDRDiagItemItem(TypedDict, total=False):
    pair: Required[int]
    status: Required[TdrStatus]
    distance_cm: Required[int]
    variance_cm: NotRequired[int]


class GetCopperTDRDiagItem(TypedDict):
    interface: Required[IfName]
    pairs: Required[list[GetCopperTDRDiagItemItem]]


class IGetCopperTDRDiag(BaseInterface):
    """
    Get copper cable TDR diagnostic results

    >>> IGetCopperTDRDiag().clean_result([\
        {\
            "interface": "Gi 0/1",\
            "pairs": [\
                {"pair": 1, "status": "T", "distance_cm": 600},\
                {"pair": 2, "status": "T", "distance_cm": 600},\
                {"pair": 3, "status": "T", "distance_cm": 600},\
                {"pair": 4, "status": "T", "distance_cm": 600}\
            ]\
        },\
        {\
            "interface": "Gi 0/2",\
            "pairs": [\
                {"pair": 1, "status": "T",\
                    "distance_cm": 600, "variance_cm": 200},\
                {"pair": 2, "status": "S",\
                    "distance_cm": 300, "variance_cm": "200"},\
                {"pair": 3, "status": "O", "distance_cm": 0},\
                {"pair": 4, "status": "O", "distance_cm": 0}\
            ]\
        }\
    ])
    [{'interface': 'Gi 0/1',\
        'pairs': [{'pair': 1, 'status': 'T', 'distance_cm': 600},\
                 {'pair': 2, 'status': 'T', 'distance_cm': 600},\
                 {'pair': 3, 'status': 'T', 'distance_cm': 600},\
                 {'pair': 4, 'status': 'T', 'distance_cm': 600}]},\
     {'interface': 'Gi 0/2',\
        'pairs': [{'pair': 1, 'status': 'T',\
                    'distance_cm': 600, 'variance_cm': 200},\
                 {'pair': 2, 'status': 'S',\
                    'distance_cm': 300, 'variance_cm': 200},\
                 {'pair': 3, 'status': 'O', 'distance_cm': 0},\
                 {'pair': 4, 'status': 'O', 'distance_cm': 0}]}]
    """

    interface = InterfaceNameParameter(required=False)
    returns = list[GetCopperTDRDiagItem]
