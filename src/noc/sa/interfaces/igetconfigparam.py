# ---------------------------------------------------------------------
# IGetConfigParam interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface


class GetConfigParamScopes(TypedDict, total=False):
    scope: Required[str]
    value: NotRequired[str]


class GetConfigParam(TypedDict, total=False):
    param: Required[str]
    value: Required[str]
    scopes: Required[list[GetConfigParamScopes]]
    measurement: NotRequired[str]


class IGetConfigParam(BaseInterface):
    returns = list[GetConfigParam]
