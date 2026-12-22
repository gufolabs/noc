# ----------------------------------------------------------------------
# confdbquery constants
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.adapters.base import BooleanParameter, IntParameter, StringParameter
from noc.models.types.ipparameter import IPParameter

TYPE_MAP = {
    "str": StringParameter(),
    "int": IntParameter(),
    "bool": BooleanParameter(),
    "ip": IPParameter(),
}
