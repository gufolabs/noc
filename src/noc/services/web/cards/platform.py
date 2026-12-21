# ----------------------------------------------------------------------
# Platform card
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.models.platform import Platform

from .base import BaseCard


class PlatformCard(BaseCard):
    name = "platform"
    default_template_name = "platform"
    model = Platform

    def get_data(self):
        return {"object": self.object}
