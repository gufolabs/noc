# ---------------------------------------------------------------------
# metricaction constants
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.base import (
    BooleanParameter,
    FloatParameter,
    IntParameter,
    Parameter,
    StringParameter,
)

TYPE_MAP: dict[str, Parameter] = {
    "str": StringParameter(),
    "int": IntParameter(),
    "float": FloatParameter(),
    "bool": BooleanParameter(),
}
