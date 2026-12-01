# ---------------------------------------------------------------------
# Dahua.DH.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress

# NOC modules
from noc.core.script.base import BaseScript
from noc.sa.interfaces.igetconfig import IGetConfig


class Script(BaseScript):
    name = "Dahua.DH.get_config"
    interface = IGetConfig
    config_sections = [
        "General",
        "Network",
        "RTSP",
        "VideoColor",
        "VideoInOptions",
        "Encode",
        "VideoStandard",
        # "Ptz",
        "VideoInDayNight",
        "NTP",
        "VideoWidget",
        "ChannelTitle",
    ]  # "VideoOut"

    def execute(self, **kwargs):
        res = self.http.get(
            "/cgi-bin/configManager.cgi?action=getConfig&{}".format(
                "&".join("{}={}".format("name", c) for c in self.config_sections)
            )
        )
        ptz = ""
        if not self.is_rvi:
            # Ptz check
            with suppress(self.http.HTTPError):
                ptz = self.http.get("/cgi-bin/configManager.cgi?action=getConfig&name=Ptz")
        users_info = self.http.get("/cgi-bin/userManager.cgi?action=getUserInfoAll")

        return res + ptz + users_info
