# ---------------------------------------------------------------------
# Eltex.SMG.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import EltexSMGProfile


class Script(BaseGetVersion[EltexSMGProfile]):
    name = "Eltex.SMG.get_version"
    cache = True

    def execute_snmp(self) -> GetVersion:
        v = self.snmp.get("1.3.6.1.4.1.35265.1.29.3.0", cached=True)
        if v:
            match = self.re_search(r"^V\.(?P<version>\S+)\s(?P<platform>\d+)", v)
            version = match.group("version")
            platform = "SMG-" + match.group("platform")
            return {"vendor": "Eltex", "platform": platform, "version": version}
        raise self.NotSupportedError

    def execute_cli(self) -> GetVersion:
        self.cli("sh")
        version = self.cli("cat /usr/local/version")
        # platform = self.cli("cat /usr/share/mibs/eltex/eltex-smg.mib")
        return {"vendor": "Eltex", "platform": "SMG", "version": version}
