# ---------------------------------------------------------------------
# IGetConfigParam interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class GetConfigParamScopes(TypedDict, total=False):
    """Config parameter value per scope.

    Attributes:
        scope: scope name (e.g. "noc::config::param")
        value: parameter value in the scope
    """

    scope: Required[str]
    value: NotRequired[str]


class GetConfigParam(TypedDict, total=False):
    """Config parameter record.

    Attributes:
        param: parameter name
        value: parameter value
        scopes: values per scope
        measurement: measurement (units)
    """

    param: Required[str]
    value: Required[str]
    scopes: Required[list[GetConfigParamScopes]]
    measurement: NotRequired[str]


class IGetConfigParam(BaseInterface):
    """Named configuration parameters."""

    returns = list[GetConfigParam]


class BaseGetConfigParam[Q: BaseProfile = BaseProfile](BaseScript[list[GetConfigParam], Q]):
    """Get config parameters: named values extracted from the device configuration.

    Result is a list of parameters with values (optionally per scope).
    """

    def execute(self, **kwargs: Any) -> list[GetConfigParam]:
        return super().execute(**kwargs)

    interface = IGetConfigParam
