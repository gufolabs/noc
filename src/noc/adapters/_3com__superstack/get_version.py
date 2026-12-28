# ----------------------------------------------------------------------
# 3Com.SuperStack.get_version
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import _3ComSuperStackProfile


class Script(BaseGetVersion[_3ComSuperStackProfile]):
    name = "3Com.SuperStack.get_version"
    cache = True

    rx_version = re.compile(r"Operational Version\s+(?P<version>\S+)", re.MULTILINE | re.DOTALL)
    rx_platform = re.compile(r"\-+3Com\s(?P<platform>[A-Za-z\d\s]+)\-+.*", re.MULTILINE | re.DOTALL)

    def execute(self, **kwargs: Any) -> GetVersion:
        p = self.motd
        platform = self.ensure_search(self.rx_platform, p).group("platform")
        v = self.cli("system display")
        v = v.replace(":", "")
        version = self.ensure_search(self.rx_version, v).group("version")
        return {"vendor": "3Com", "platform": platform, "version": version}
