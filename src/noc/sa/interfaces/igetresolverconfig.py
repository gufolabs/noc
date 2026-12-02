# ---------------------------------------------------------------------
# IGetResolverConfig interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import NotRequired, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .types import IP


class GetResolverConfig(TypedDict, total=False):
    domain: NotRequired[str]
    search: NotRequired[list[str]]
    nameservers: NotRequired[list[IP]]


class IGetResolverConfig(BaseInterface):
    returns = GetResolverConfig
