# ----------------------------------------------------------------------
# InteractionHub
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import logging
from typing import Any

# NOC modules
from noc.core.wf.interaction import Interaction
from noc.models.state import State


class InteractionHub:
    """
    Return available interaction on object
    If interaction is not supported - return None
    If interaction is supported - return enabled/disabled
    """

    def __init__(self, obj) -> None:
        self.logger = logging.getLogger(__name__)
        self.__supported_interactions: set[Interaction] = self.load_supported_interactions()
        self.__state: State = obj.state or obj.object_profile.workflow.get_default_state()

    @staticmethod
    def load_supported_interactions():
        return {i for i in Interaction if "sa.ManagedObject" in i.config.models}

    def __getattr__(self, name: str, default: Any | None = None) -> Any | None:
        if name not in self.__supported_interactions:
            return None
        return self.__state.is_enabled_interaction(name)

    def __contains__(self, interaction: str | Interaction) -> bool:
        if interaction not in self.__supported_interactions:
            return False
        return self.__state.is_enabled_interaction(interaction)
