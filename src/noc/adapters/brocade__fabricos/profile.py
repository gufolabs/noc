# ---------------------------------------------------------------------
# Vendor: Brocade
# OS:     FabricOS
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------


# NOC modules
from noc.core.profile.base import BaseProfile


class BrocadeFabricOSProfile(BaseProfile):
    name = "Brocade.FabricOS"

    pattern_prompt = rb"\S+:\S+>"
