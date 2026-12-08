# ---------------------------------------------------------------------
# IAuthenticationForn interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class AuthenticationFormItem(TypedDict):
    """Authentication form field definition.

    Attributes:
        xtype: field type (e.g. "username", "password", "token")
        name: field name
    """

    xtype: Required[str]
    name: Required[str]


class IAuthenticationForm(BaseInterface):
    """Fields of the device authentication form."""

    returns = list[AuthenticationFormItem]


class BaseAuthenticationForm[Q: BaseProfile = BaseProfile](
    BaseScript[list[AuthenticationFormItem], Q]
):
    """Get the list of fields required by the device authentication form.

    Result is a list of form fields (type and name) the user
    must fill in to authenticate.
    """

    def execute(self, **kwargs: Any) -> list[AuthenticationFormItem]:
        return super().execute(**kwargs)

    interface = IAuthenticationForm
