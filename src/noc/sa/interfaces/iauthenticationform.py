# ---------------------------------------------------------------------
# IAuthenticationForn interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface


class AuthenticationFormItem(TypedDict):
    xtype: Required[str]
    name: Required[str]


class IAuthenticationForm(BaseInterface):
    returns = list[AuthenticationFormItem]
