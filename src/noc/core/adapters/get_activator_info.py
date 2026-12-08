# ---------------------------------------------------------------------
# IGetActivatorInfo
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


class GetActivatorInfoScripts(TypedDict):
    """Activator script execution record.

    Attributes:
        script: script name
        object_name: managed object name
        address: device management address
        start_time: execution start timestamp
        timeout: execution timeout
    """

    script: Required[str]
    object_name: Required[str]
    address: Required[str]
    start_time: Required[int]
    timeout: Required[int]


class GetActivatorInfo(TypedDict):
    """Script runner (activator) pool instance state.

    Attributes:
        timestamp: report timestamp
        pool: runner pool name
        instance: runner instance name
        state: runner state
        last_state_change: timestamp of the last state change
        max_scripts: maximum concurrent scripts
        current_scripts: currently running scripts
        scripts_processed: total processed scripts
        scripts_failed: total failed scripts
        scripts: list of running script records
    """

    timestamp: Required[int]
    pool: Required[str]
    instance: Required[str]
    state: Required[str]
    last_state_change: Required[int]
    max_scripts: Required[int]
    current_scripts: Required[int]
    scripts_processed: Required[int]
    scripts_failed: Required[int]
    scripts: Required[list[GetActivatorInfoScripts]]


class IGetActivatorInfo(BaseInterface):
    """Script runner (activator) pool instance state."""

    returns = list[GetActivatorInfo]


class BaseGetActivatorInfo[Q: BaseProfile = BaseProfile](BaseScript[list[GetActivatorInfo], Q]):
    """Get script runner (activator) pool instance state.

    Result is a list of runner pool instances with their running
    scripts and counters.
    """

    def execute(self, **kwargs: Any) -> list[GetActivatorInfo]:
        return super().execute(**kwargs)

    interface = IGetActivatorInfo
