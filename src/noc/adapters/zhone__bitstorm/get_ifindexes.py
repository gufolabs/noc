# ---------------------------------------------------------------------
# Zhone.Bitstorm.get_ifindexes
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetifindexes import BaseGetIfindexes

from .profile import ZhoneBitstormProfile


class Script(BaseGetIfindexes[ZhoneBitstormProfile]):
    name = "Zhone.Bitstorm.get_ifindexes"

    MAX_GETNEXT_RETIRES = 1
