# ---------------------------------------------------------------------
# Alentis.NetPing.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import json

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import AlentisNetPingProfile


class Script(BaseGetConfig[AlentisNetPingProfile]):
    name = "Alentis.NetPing.get_config"

    def execute(self, **kwargs) -> list[GetConfigItem] | str:
        r = ""
        for url in [
            "/setup_get.cgi",
            "/termo_get.cgi",
            "/remcom_get.cgi",
            "/relay_get.cgi",
            "/sms_get.cgi",
            "/sendmail_get.cgi",
            "/io_get.cgi",
            "/curdet_get.cgi",
            "/ir_get.cgi",
            "/logic_get.cgi",
            "/pwr_get.cgi",
        ]:
            conf = self.profile.var_data(self, url)
            conf = json.dumps(conf, sort_keys=True, indent=4, separators=(",", ": "))
            r = r + conf + "\n\n"
        return r
