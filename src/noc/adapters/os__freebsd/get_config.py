# ---------------------------------------------------------------------
# OS.FreeBSD.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import OSFreeBSDProfile


class Script(BaseGetConfig[OSFreeBSDProfile]):
    name = "OS.FreeBSD.get_config"
    rx_not_found = re.compile(r"^cat:.+?No (?:match|such file or directory)")
    configs = ["/etc/rc.conf", "/etc/rc.conf.d/*", "/usr/local/etc/rc.conf.d/*", "/etc/rc.local"]

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = ""
        for c in self.configs:
            conf = self.cli(f"cat -v {c} ; echo")
            match = self.rx_not_found.search(conf)
            if not match:
                config = f"{config}\n## {c}\n{conf}\n"

        config = self.strip_first_lines(config, 1)
        return self.cleaned_config(config)
