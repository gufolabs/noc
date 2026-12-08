# ---------------------------------------------------------------------
# Huawei.VRP.get_tech_support
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_tech_support import BaseGetTechSupport
from noc.core.comp import smart_text

from .profile import HuaweiVRPProfile


class Script(BaseGetTechSupport[HuaweiVRPProfile]):
    name = "Huawei.VRP.get_tech_support"

    def execute_cli(self, **kwargs):
        try:
            c = self.cli("display diagnostic-information")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        return smart_text(c, errors="ignore").encode()
