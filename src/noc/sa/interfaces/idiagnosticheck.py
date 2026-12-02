# ---------------------------------------------------------------------
# IDiagnosticCheck
# SAE service to check address availability
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import Labels, defaults

from .base import DictListParameter, DictParameter, IntParameter, IPParameter, StringParameter
from .types import IP


class DiagnosticCheckError(TypedDict, total=False):
    code: Required[str]
    message: NotRequired[str]
    is_access: NotRequired[bool]
    is_available: NotRequired[bool]


class DiagnosticCheckData(TypedDict):
    name: Required[str]
    value: Required[str]


class DiagnosticCheckMetrics(TypedDict, total=False):
    metric_type: Required[str]
    value: Required[float]
    labels: NotRequired[Annotated[list[str], Labels()]]


class DiagnosticCheck(TypedDict, total=False):
    status: Required[bool]
    address: NotRequired[IP]
    port: NotRequired[int]
    skipped: Required[Annotated[bool, defaults(skipped=False)]]
    error: NotRequired[DiagnosticCheckError]
    data: NotRequired[list[DiagnosticCheckData]]
    metrics: NotRequired[list[DiagnosticCheckMetrics]]


class IDiagnosticCheck(BaseInterface):
    checks = DictListParameter(
        attrs={
            "name": StringParameter(required=True),
            "args": DictParameter(required=False),
            "address": IPParameter(required=False),
            "port": IntParameter(required=False),
        },
        required=True,
    )
    returns = list[DiagnosticCheck]
