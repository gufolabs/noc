# ---------------------------------------------------------------------
# SecurityCode.Kontinent.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------
# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import SecurityCodeKontinentProfile


class Script(BaseGetVersion[SecurityCodeKontinentProfile]):
    name = "SecurityCode.Kontinent.get_version"

    def execute_snmp(self, **kwargs: Any) -> GetVersion:
        return cast(
            "GetVersion", {"vendor": "SecurityCode", "version": None, "platform": "Kontinent"}
        )
