# ---------------------------------------------------------------------
# Vendor: Juniper
# OS:     ScreenOS
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------


# NOC modules
from noc.core.profile.base import BaseProfile


class JuniperScreenOSProfile(BaseProfile):
    name = "Juniper.ScreenOS"

    pattern_prompt = rb"^\s*\S*-> "
    pattern_more = [(rb"^--- more ---", b" ")]
    # command_disable_pager="set console page 0"
