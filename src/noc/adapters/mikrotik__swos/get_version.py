# ---------------------------------------------------------------------
# MikroTik.SwOS.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import codecs
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import MikroTikSwOSProfile


class Script(BaseGetVersion[MikroTikSwOSProfile]):
    name = "MikroTik.SwOS.get_version"
    cache = True

    def execute(self, **kwargs: Any) -> GetVersion:
        sys_info = self.profile.parseBrokenJson(self.http.get("/sys.b", cached=True, eof_mark=b"}"))
        return {
            "vendor": "MikroTik",
            "platform": codecs.decode(sys_info["brd"], "hex").decode(),
            "version": codecs.decode(sys_info["ver"], "hex").decode(),
            "attributes": {"Serial Number": codecs.decode(sys_info["sid"], "hex").decode()},
        }
