# ---------------------------------------------------------------------
# Juniper.JUNOS.get_tech_support
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_tech_support import BaseGetTechSupport
from noc.core.comp import smart_text

from .profile import JuniperJUNOSProfile


class Script(BaseGetTechSupport[JuniperJUNOSProfile]):
    name = "Juniper.JUNOS.get_tech_support"

    def execute(self, **kwargs: Any):
        c = self.cli("request support information")
        return smart_text(c, errors="ignore").encode()
