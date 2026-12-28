# ---------------------------------------------------------------------
# Iskratel.ESCOM.get_tech_support
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_tech_support import BaseGetTechSupport
from noc.core.comp import smart_text

from .profile import IskratelESCOMProfile


class Script(BaseGetTechSupport[IskratelESCOMProfile]):
    name = "Iskratel.ESCOM.get_tech_support"

    def execute(self, **kwargs: Any):
        try:
            c = self.cli("show tech-support")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        return smart_text(c, errors="ignore").encode()
