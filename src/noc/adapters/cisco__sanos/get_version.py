# ---------------------------------------------------------------------
# Cisco.SANOS.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.text import ensure_search

from .profile import CiscoSANOSProfile

rx_platform = re.compile(r"^Hardware\n\s+cisco\s+(?P<platform>MDS\s+\S+)", re.MULTILINE)
rx_version = re.compile(
    r"^Software\n\s+BIOS:\s+version\s+\S+\n\s+loader:\s+version\s+\S+\n"
    r"\s+kickstart:\s+version\s+\S+\n\s+system:\s+version\s+(?P<version>\S+)\n",
    re.MULTILINE | re.DOTALL,
)
rx_image = re.compile(
    r"system image file is:\s+bootflash:\/(?P<image>\S+)", re.MULTILINE | re.DOTALL
)


class Script(BaseGetVersion[CiscoSANOSProfile]):
    name = "Cisco.SANOS.get_version"
    cache = True

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show hardware")
        platform = ensure_search(rx_platform, v).group("platform")
        version = ensure_search(rx_version, v).group("version")
        image = ensure_search(rx_image, v).group("image")
        return {
            "vendor": "Cisco",
            "platform": platform,
            "version": version,
            "attributes": {"image": image},
        }
