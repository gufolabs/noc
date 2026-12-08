# ---------------------------------------------------------------------
# IDiagnosticCheck
# SAE service to check address availability
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated, Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import (
    DictListParameter,
    DictParameter,
    IntParameter,
    IPParameter,
    StringParameter,
)
from noc.core.interface.schema import Labels, defaults
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import IP


class DiagnosticCheckError(TypedDict, total=False):
    """Diagnostic check error record.

    Attributes:
        code: error code
        message: error message
        is_access: access error (authentication)
        is_available: availability error (device unreachable)
    """

    code: Required[str]
    message: NotRequired[str]
    is_access: NotRequired[bool]
    is_available: NotRequired[bool]


class DiagnosticCheckData(TypedDict):
    """Diagnostic check data record.

    Attributes:
        name: data name
        value: data value
    """

    name: Required[str]
    value: Required[str]


class DiagnosticCheckMetrics(TypedDict, total=False):
    """Diagnostic check metric record.

    Attributes:
        metric_type: metric type
        value: metric value
        labels: metric labels
    """

    metric_type: Required[str]
    value: Required[float]
    labels: NotRequired[Annotated[list[str], Labels()]]


class DiagnosticCheck(TypedDict, total=False):
    """Script result: a single diagnostic check.

    Attributes:
        status: check passed
        address: address the check was run against
        port: port the check was run against
        skipped: check was skipped
        error: error record (if the check failed)
        data: data records
        metrics: metric records
    """

    status: Required[bool]
    address: NotRequired[IP]
    port: NotRequired[int]
    skipped: Required[Annotated[bool, defaults(skipped=False)]]
    error: NotRequired[DiagnosticCheckError]
    data: NotRequired[list[DiagnosticCheckData]]
    metrics: NotRequired[list[DiagnosticCheckMetrics]]


class IDiagnosticCheck(BaseInterface):
    """Diagnostic checks (e.g. address availability)."""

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


class BaseDiagnosticCheck[Q: BaseProfile = BaseProfile](BaseScript[list[DiagnosticCheck], Q]):
    """Run a set of diagnostic checks (e.g. IP address availability).

    Result is a list of check outcomes (status, error, data, metrics)
    corresponding to the requested checks.
    """

    def execute(self, *, checks: list[dict[str, Any]], **kwargs: Any) -> list[DiagnosticCheck]:
        return super().execute(checks=checks, **kwargs)

    interface = IDiagnosticCheck
