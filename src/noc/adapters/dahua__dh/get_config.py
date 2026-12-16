# ---------------------------------------------------------------------
# Dahua.DH.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem
from noc.core.script.http.base import HTTPError

from .profile import DahuaDHProfile


class Script(BaseGetConfig[DahuaDHProfile]):
    name = "Dahua.DH.get_config"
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

    def execute(self, **kwargs) -> list[GetConfigItem] | str:
        res = self.http.get(
            "/cgi-bin/configManager.cgi?action=getConfig&{}".format(
                "&".join("{}={}".format("name", c) for c in self.config_sections)
            )
        )
        ptz = ""
        if not self.is_rvi:
            # Ptz check
            with suppress(HTTPError):
                ptz = self.http.get("/cgi-bin/configManager.cgi?action=getConfig&name=Ptz")
        users_info = self.http.get("/cgi-bin/userManager.cgi?action=getUserInfoAll")

        return res + ptz + users_info
