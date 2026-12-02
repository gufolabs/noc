# ---------------------------------------------------------------------
# HP.ProCurve.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetfqdn import BaseGetFQDN

from .profile import HPProCurveProfile


class Script(BaseGetFQDN[HPProCurveProfile]):
    name = "HP.ProCurve.get_fqdn"
