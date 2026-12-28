# ---------------------------------------------------------------------
# Extreme.XOS.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import ExtremeXOSProfile


class Script(BaseGetVersion[ExtremeXOSProfile]):
    name = "Extreme.XOS.get_version"
    cache = True

    rx_platform = re.compile(r"^Card type:\s+(?P<platform>\S+)", re.MULTILINE)
    rx_version = re.compile(r"^(?:EXOS )?[Vv]ersion:\s+(?P<version>\S+)", re.MULTILINE)
    rx_active_slot = re.compile(r"^\*\S+\s[\d-]+\s(?P<slot_num>[\d-])", re.MULTILINE)

    def execute(self, **kwargs: Any) -> GetVersion:
        try:
            v = self.cli("debug hal show version")
        except self.CLISyntaxError:
            v = self.cli("debug hal show stacking active", ignore_errors=True)
            match = self.rx_active_slot.search(v)
            slot = match.group(1) if match else 1
            v = self.cli(f"debug hal show version slot {slot}")
        platform = self.ensure_search(self.rx_platform, v).group("platform")
        version = self.ensure_search(self.rx_version, v).group("version")
        return {"vendor": "Extreme", "platform": platform, "version": version}
