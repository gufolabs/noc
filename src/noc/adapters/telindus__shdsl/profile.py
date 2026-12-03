# ---------------------------------------------------------------------
# Vendor: Telindus
# OS:     SHDSL
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------
# NOC modules
from noc.core.profile.base import BaseProfile


class TelindusSHDSLProfile(BaseProfile):
    name = "Telindus.SHDSL"

    username_submit = b"\r"
    password_submit = b"\r"
    command_exit = "DISCONNECT"
