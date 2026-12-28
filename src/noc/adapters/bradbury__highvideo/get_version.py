# ---------------------------------------------------------------------
# Bradbury.HighVideo.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import BradburyHighVideoProfile


class Script(BaseGetVersion[BradburyHighVideoProfile]):
    name = "Bradbury.HighVideo.get_version"

    def execute(self, **kwargs: Any) -> GetVersion:
        version = ""

        return {
            "vendor": "Bradbury",
            "platform": "HighVideo",
            "version": version or "Unknown",
        }
