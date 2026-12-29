# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import (
    BooleanParameter,
    IntParameter,
    IPParameter,
    StringParameter,
)
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class Ping(TypedDict, total=False):
    """Ping result statistics.

    Attributes:
        success: number of replies received
        count: number of packets sent
        min: minimum RTT in ms
        avg: average RTT in ms
        max: maximum RTT in ms
    """

    success: Required[int]
    count: Required[int]
    min: NotRequired[float]
    avg: NotRequired[float]
    max: NotRequired[float]


class IPing(BaseInterface):
    """Ping an address."""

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

    def clean_check_result(self, check, result) -> dict[str, Any]:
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


class BasePing[Q: BaseProfile = BaseProfile](BaseScript[Ping, Q]):
    """Ping an address from the device.

    Result contains the reply statistics: success/count and
    min/avg/max RTT in milliseconds.
    """

    def execute(
        self,
        *,
        address: str,
        count: int | None = None,
        source_address: str | None = None,
        size: int | None = None,
        df: bool | None = None,
        vrf: str | None = None,
        **kwargs: Any,
    ) -> Ping:
        return super().execute(
            address=address,
            count=count,
            source_address=source_address,
            size=size,
            df=df,
            vrf=vrf,
            **kwargs,
        )

    def execute_cli(
        self,
        *,
        address: str | None = None,
        count: int | None = None,
        source_address: str | None = None,
        size: int | None = None,
        df: bool | None = None,
        vrf: str | None = None,
        **kwargs: Any,
    ) -> Ping:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    interface = IPing
