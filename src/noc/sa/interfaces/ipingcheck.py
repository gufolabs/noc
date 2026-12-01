# ---------------------------------------------------------------------
# IPingCheck
# SAE service to check address availability
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import IPParameter, ListOfParameter, StringParameter
from .types import IP


class PingCheckItem(TypedDict):
    ip: Required[IP]
    status: Required[bool]


class IPingCheck(BaseInterface):
    activator_name = StringParameter()
    addresses = ListOfParameter(IPParameter())
    returns = list[PingCheckItem]
