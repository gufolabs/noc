# ---------------------------------------------------------------------
# Generic.Host.configure
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.commands import BaseCommands, Commands

from .profile import GenericHostProfile


class Script(BaseCommands[GenericHostProfile]):
    """
    Enter a configuration mode and execute a list of CLI commands.
    return a list of results
    """

    name = "Generic.Host.configure"
    requires = []

    def execute(self, commands, ignore_cli_errors=False, **kwargs: Any) -> Commands:
        def safe_cli(c):
            try:
                return self.cli(c)
            except self.CLISyntaxError as e:
                return f"%ERROR: {e}"

        cli = safe_cli if ignore_cli_errors else self.cli
        with self.configure():
            r = {"output": [cli(c) for c in commands]}
        self.save_config()
        return cast("Commands", r)
