# ---------------------------------------------------------------------
# OS.Linux.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import OSLinuxProfile


class Script(BaseGetConfig[OSLinuxProfile]):
    name = "OS.Linux.get_config"

    always_prefer = "С"

    def execute(self, **kwargs) -> list[GetConfigItem] | str:
        config = ""
        sstring = "-----BEGIN CONFIG BLOCK-----"
        estring = "-----END CONFIG BLOCK-----"
        clicommands = [
            "rpm -qa | sort",
            "cat /etc/fstab",
            'systemctl --all --no-pager | grep -v "session-.*Session"',
        ]
        for command in clicommands:
            config = config + (sstring + "\n" + self.cli(command) + estring + "\n")
        return config
