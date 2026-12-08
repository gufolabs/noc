# ---------------------------------------------------------------------
# Telecom.CPE.get_interface_status_ex
# ---------------------------------------------------------------------
# Copyright (C) 2023-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_interface_status_ex import BaseGetInterfaceStatusEx

from .profile import TelecomCPEProfile


class Script(BaseGetInterfaceStatusEx[TelecomCPEProfile]):
    name = "Telecom.CPE.get_interface_status_ex"
