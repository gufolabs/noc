# ---------------------------------------------------------------------
# IGetCPEStatus
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import NoBin, defaults

from .base import DictListParameter, IntParameter, StringParameter
from .types import MAC, IfName


class GetCPEStatus(TypedDict, total=False):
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
