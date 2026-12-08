# ---------------------------------------------------------------------
# Eltex.SMG.get_interface_status_ex
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_interface_status_ex import (
    Script as GetInterfaceStatusExScript,
)


class Script(GetInterfaceStatusExScript):
    name = "Eltex.SMG.get_interface_status_ex"
    cache = True
