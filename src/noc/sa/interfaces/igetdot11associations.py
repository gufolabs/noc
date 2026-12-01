# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .types import MAC, IPv4


class GetDot11AssociationsItem(TypedDict, total=False):
    mac: Required[MAC]
    ip: NotRequired[IPv4]


class IGetDot11Associations(BaseInterface):
    returns = list[GetDot11AssociationsItem]
