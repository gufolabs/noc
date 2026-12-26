# ---------------------------------------------------------------------
# Cisco.ASA.get_capabilities_ex
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------
# Python modules
import re

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import CiscoASAProfile


class Script(BaseGetCapabilities[CiscoASAProfile]):
    name = "Cisco.ASA.get_capabilities"

    sec_mode = re.compile(r".+?: (?P<mode>multiple|single|noconfirm)\s+", re.MULTILINE | re.DOTALL)

    @false_on_cli_error
    def execute_platform_cli(self, caps) -> None:
        caps["Cisco | ASA | Security | Context | Mode"] = "nosupport"
        v = self.cli("show mode")
        if "Invalid input detected at" not in v:
            match = self.ensure_search(self.sec_mode, v)
            sec_mode = match.group("mode")
            self.logger.debug("Mode %s", sec_mode)
            caps["Cisco | ASA | Security | Context | Mode"] = sec_mode
