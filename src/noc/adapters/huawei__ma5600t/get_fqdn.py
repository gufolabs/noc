# ---------------------------------------------------------------------
# Huawei.MA5600T.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import HuaweiMA5600TProfile


class Script(BaseGetFQDN[HuaweiMA5600TProfile]):
    name = "Huawei.MA5600T.get_fqdn"
