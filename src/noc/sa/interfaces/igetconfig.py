# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import DictParameter, ListOfParameter, StringParameter


class ConfigPolicy(StrEnum):
    """Config retrieval policies"""

    RUNNING = "r"  # Prefer running config
    STARTUP = "s"  # Prefer startup config


class IGetConfig(BaseInterface):
    policy = StringParameter(
        choices=[c.value for c in ConfigPolicy],
        default="r",
        required=True,
    )
    returns = (
        ListOfParameter(
            element=DictParameter(attrs={"name": StringParameter(), "config": StringParameter()})
        )
        | StringParameter()
    )
    preview = "NOC.sa.managedobject.scripts.TextPreview"
