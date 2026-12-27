# ---------------------------------------------------------------------
# IGetCPEStatus
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated, Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import DictListParameter, IntParameter, StringParameter
from noc.core.interface.schema import NoBin, defaults
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import MAC, IfName


class GetCPEStatus(TypedDict, total=False):
    """CPE operational status.

    Attributes:
        interface: controller's physical interface leading to the CPE
        local_id: local CPE ID
        global_id: global CPE ID
        oper_status: operationally up
    """

    interface: NotRequired[IfName]
    local_id: Required[str]
    global_id: Required[Annotated[MAC, NoBin()] | str]
    oper_status: Required[Annotated[bool, defaults(oper_status=False)]]


class IGetCPEStatus(BaseInterface):
    """
    Returns CPE status
    """

    cpes = DictListParameter(
        attrs={"local_id": StringParameter(required=True), "ifindex": IntParameter()},
        required=False,
    )
    returns = list[GetCPEStatus]


class BaseGetCPEStatus[Q: BaseProfile = BaseProfile](BaseScript[list[GetCPEStatus], Q]):
    """Get CPE operational status.

    Result is a list of CPEs with their operational state and
    the controller interface they are connected to.
    """

    def execute(
        self, *, cpes: list[dict[str, Any]] | None = None, **kwargs: Any
    ) -> list[GetCPEStatus]:
        return super().execute(cpes=cpes, **kwargs)

    def execute_cli(
        self, *, cpes: list[dict[str, Any]] | None = None, **kwargs: Any
    ) -> list[GetCPEStatus]:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    def execute_snmp(
        self, *, cpes: list[dict[str, Any]] | None = None, **kwargs: Any
    ) -> list[GetCPEStatus]:
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetCPEStatus
