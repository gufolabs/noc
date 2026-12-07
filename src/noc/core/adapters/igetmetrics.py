# ---------------------------------------------------------------------
# IGetMetrics interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Annotated, Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import (
    DictListParameter,
    IntParameter,
    OIDParameter,
    StringListParameter,
    StringParameter,
)
from noc.core.interface.schema import defaults
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class MetricType(StrEnum):
    """Metric value types.

    Attributes:
        GAUGE: instantaneous value
        COUNTER: monotonically increasing counter
        BOOL: boolean value
        DELTA: value is a delta since the previous sample
    """

    GAUGE = "gauge"
    COUNTER = "counter"
    BOOL = "bool"
    DELTA = "delta"


class GetMetrics(TypedDict, total=False):
    """Collected metric sample.

    Attributes:
        id: opaque request ID (echoes the "metrics" input)
        ts: timestamp (unix epoch)
        metric: metric name
        labels: optional metric path/labels
        value: metric value
        type: value type (MetricType)
        scale: value scale (divisor)
        units: value units
    """

    id: Required[int]
    ts: Required[int]
    metric: Required[str]
    labels: NotRequired[list[str]]
    value: Required[float]
    type: Required[MetricType]
    scale: Required[Annotated[int, defaults(scale=1)]]
    units: NotRequired[str]


class IGetMetrics(BaseInterface):
    """
    Collect metrics from managed object
    """

    metrics = DictListParameter(
        attrs={
            # Opaque id to be returned in response
            "id": IntParameter(),
            # Metric type
            "metric": StringParameter(),
            # Optional path
            "labels": StringListParameter(required=False),
            # oid hint
            "oid": OIDParameter(required=False),
            # ifindex hint
            "ifindex": IntParameter(required=False),
            # SLA probe hint
            "sla_type": StringParameter(required=False),
        },
        required=False,
    )
    collected = DictListParameter(
        attrs={
            # "cpe", "sla", "sensor", "managed_object"
            "collector": StringParameter(default="managed_object"),
            # List Metric type for collected
            "metrics": StringListParameter(),
            # Optional key labels
            "labels": StringListParameter(required=False),
            # Like settings: ifindex::<ifindex>, oid::<oid>, ac::<SC/CS/S/C>
            "hints": StringListParameter(required=False),
            "service": IntParameter(required=False),
            # Collector field id
            "sensor": IntParameter(required=False),
            "sla_probe": IntParameter(required=False),
            "cpe": IntParameter(required=False),
        },
        required=False,
    )
    returns = list[GetMetrics]


class BaseGetMetrics[Q: BaseProfile = BaseProfile](BaseScript[list[GetMetrics], Q]):
    """Collect metrics from a managed object.

    Request lists metrics (or collectors) to fetch; result is a
    list of metric samples. Used by the PM subsystem for telemetry.
    """

    def execute(
        self,
        *,
        metrics: list[dict[str, Any]] | None = None,
        collected: list[dict[str, Any]] | None = None,
        **kwargs: Any,
    ) -> list[GetMetrics]:
        return super().execute(metrics=metrics, collected=collected, **kwargs)

    interface = IGetMetrics
