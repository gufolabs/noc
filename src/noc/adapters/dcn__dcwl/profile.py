# ---------------------------------------------------------------------
# Vendor: DCN
# OS:     DCWL
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress

# NOC modules
from noc.core.profile.base import BaseProfile


class DCNDCWLProfile(BaseProfile):
    name = "DCN.DCWL"

    pattern_prompt = rb"^(?P<hostname>\S+)\s*#|~ #"
    pattern_more = [(rb"^---MORE---", b"\n"), (rb"^ --More-- ", b"\n")]
    command_submit = b"\n"
    command_exit = "exit"
    pattern_syntax_error = rb"Invalid command\."

    matchers = {"is_wl8200": {"platform": {"$regex": "WL8200-TL3.+"}}}

    class shell:
        """Switch context manager to use with "with" statement"""

        def __init__(self, script) -> None:
            self.script = script
            self.on_session = False

        def __enter__(self) -> None:
            """Enter switch context"""
            with suppress(self.script.CLISyntaxError):
                self.script.cli("shell")
                self.on_session = True

        def __exit__(self, exc_type, exc_val, exc_tb) -> None:
            """Leave switch context"""
            if exc_type is None and self.on_session:
                self.script.cli("exit\r")

    INTERFACE_TYPES = {
        "lo": "loopback",  # Loopback
        "brv": "SVI",  # No comment
        "eth": "physical",  # No comment
        "wla": "physical",  # No comment
    }

    @classmethod
    def get_interface_type(cls, name):
        return cls.INTERFACE_TYPES.get(name[:3])

    @staticmethod
    def table_parser(v):
        """
        Parse table
        """
        r = {}
        for line in v.splitlines():
            if not line.strip(" -"):
                continue
            value = line.split(" ", 1)
            if len(value) == 2:
                r[value[0].strip()] = value[1].strip()
            else:
                r[value[0]] = None
        return r
