# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import BooleanParameter, IntParameter, IPParameter, StringParameter


class Ping(TypedDict, total=False):
    success: Required[int]
    count: Required[int]
    min: NotRequired[float]
    avg: NotRequired[float]
    max: NotRequired[float]


class IPing(BaseInterface):
    check = "remoteping"
    check_script = "ping"

    address = IPParameter()
    count = IntParameter(required=False)
    source_address = IPParameter(required=False)
    size = IntParameter(required=False)
    df = BooleanParameter(required=False)
    vrf = StringParameter(required=False)
    returns = Ping

    def get_check_params(self, check):
        return {"address": check["address"]}

    def clean_check_result(self, check, result):
        return {
            "status": bool(result["success"]),
            "address": check["address"],
            "metrics": [
                {
                    "metric_type": "Check | Result",
                    "value": result["success"],
                    "labels": [
                        f"noc::check::name::{self.check}",
                        f"noc::check::arg0::{check['address']}",
                    ],
                }
            ],
        }
