# ---------------------------------------------------------------------
# IGetVerson interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface


class GetVersion(TypedDict, total=False):
    vendor: Required[str]
    platform: Required[str]
    version: Required[str]
    image: NotRequired[str]
    attributes: NotRequired[dict[str, object]]


class IGetVersion(BaseInterface):
    returns = GetVersion
