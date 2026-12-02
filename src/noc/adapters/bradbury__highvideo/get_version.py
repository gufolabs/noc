# ---------------------------------------------------------------------
# Bradbury.HighVideo.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetversion import BaseGetVersion, GetVersion

from .profile import BradburyHighVideoProfile


class Script(BaseGetVersion[BradburyHighVideoProfile]):
    name = "Bradbury.HighVideo.get_version"

    def execute(self) -> GetVersion:
        version = ""

        return {
            "vendor": "Bradbury",
            "platform": "HighVideo",
            "version": version or "Unknown",
        }
