# ---------------------------------------------------------------------
# IGetConfig interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Any, NotRequired, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import StringParameter
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class ConfigPolicy(StrEnum):
    """Config retrieval policies"""

    RUNNING = "r"  # Prefer running config
    STARTUP = "s"  # Prefer startup config


class GetConfigItem(TypedDict, total=False):
    """Named configuration block.

    Attributes:
        name: configuration block name
        config: configuration text
    """

    name: NotRequired[str]
    config: NotRequired[str]


class IGetConfig(BaseInterface):
    """Running configuration."""

    policy = StringParameter(
        choices=[c.value for c in ConfigPolicy],
        default="r",
        required=True,
    )
    returns = list[GetConfigItem] | str
    preview = "NOC.sa.managedobject.scripts.TextPreview"


class BaseGetConfig[Q: BaseProfile = BaseProfile](BaseScript[list[GetConfigItem] | str, Q]):
    """Get device configuration.

    Result is a list of named configuration blocks or a plain configuration text.
    """

    def execute(self, *, policy: str | None = None, **kwargs: Any) -> list[GetConfigItem] | str:
        return super().execute(policy=policy, **kwargs)

    def execute_cli(self, *, policy: str | None = None, **kwargs: Any) -> list[GetConfigItem] | str:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetConfig
