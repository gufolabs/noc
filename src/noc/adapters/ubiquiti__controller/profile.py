# ---------------------------------------------------------------------
# Vendor: Ubiquiti
# OS:     Controller
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.profile.base import BaseProfile


class UbiquitiControllerProfile(BaseProfile):
    name = "Ubiquiti.Controller"

    http_request_middleware = [
        "noc.adapters.ubiquiti__controller.middleware.ubiquityauth.UbiquitiAuthMiddeware",
    ]
