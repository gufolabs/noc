# ---------------------------------------------------------------------
# Generic.Host.run_checks
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import IPing
from noc.core.adapters.run_checks import BaseDiagnosticCheck, DiagnosticCheck
from noc.core.validators import is_ipv4

from .profile import GenericHostProfile


class Script(BaseDiagnosticCheck[GenericHostProfile]):
    """
    Execute a script with check option
    """

    name = "Generic.Host.run_checks"

    def get_script_by_check(self, check) -> str | None:
        if check == IPing.check:
            return IPing.check_script
        return None

    def execute(self, checks: list[dict[str, Any]], **kwargs: Any) -> list[DiagnosticCheck]:
        r = []
        for c in checks:
            if not is_ipv4(c["address"]):
                continue
            if c.get("script"):
                script = c["script"]
            else:
                script = self.get_script_by_check(c["name"])
            if not script or script not in self.scripts:
                r.append(
                    {
                        "check": c["name"],
                        "status": True,
                        "skipped": True,
                        "error": {
                            "code": "0",
                            "message": "Invalid script",
                        },
                    }
                )
                continue
            script = getattr(self.scripts, script)
            # interface: BaseInterface = script._interface
            if c["name"] != IPing.check:
                msg = f"Unsupported script check: {c['name']}"
                raise ValueError(msg)
            interface = IPing
            params = interface().get_check_params(c)
            result = script(**params)
            s = interface().clean_check_result(c, result)
            r.append(s)
        return cast("list[DiagnosticCheck]", r)
