# ---------------------------------------------------------------------
# TPLink.T2600G..get_interfaces
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetinterfaces import BaseGetInterfaces

from .profile import TPLinkT2600GProfile


class Script(BaseGetInterfaces[TPLinkT2600GProfile]):
    name = "TPLink.T2600G.get_interfaces"

    MAX_REPETITIONS = 10
