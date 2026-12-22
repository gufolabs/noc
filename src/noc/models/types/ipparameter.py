# ----------------------------------------------------------------------
# IPParameter
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.ip import IP


class IPParameter:
    def clean(self, value):
        return IP.prefix(value)
