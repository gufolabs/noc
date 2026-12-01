# ---------------------------------------------------------------------
# IGetActivatorInfo
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface


class GetActivatorInfoScripts(TypedDict):
    script: Required[str]
    object_name: Required[str]
    address: Required[str]
    start_time: Required[int]
    timeout: Required[int]


class GetActivatorInfo(TypedDict):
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
    returns = list[GetActivatorInfo]
