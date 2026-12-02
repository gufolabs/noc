# ---------------------------------------------------------------------
# Vendor: Sun
# OS:     iLOM3
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------


# NOC modules
from noc.core.profile.base import BaseProfile


class SuniLOM3Profile(BaseProfile):
    name = "Sun.iLOM3"

    pattern_prompt = rb"^(?:\S* )?->"
