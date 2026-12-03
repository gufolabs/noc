# ---------------------------------------------------------------------
# Vendor: Raritan
# OS:     DominionSX
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------


# NOC modules
from noc.core.profile.base import BaseProfile


class RaritanDominionSXProfile(BaseProfile):
    name = "Raritan.DominionSX"

    pattern_prompt = rb"^(\S+ > )+"
    pattern_more = [(rb"--More-- Press <ENTER> to continue.", b"\n")]
