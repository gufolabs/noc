# ---------------------------------------------------------------------
# HP.1905.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import HP1905Profile


class Script(BaseGetConfig[HP1905Profile]):
    name = "HP.1905.get_config"

    def execute(
        self, TFTP_root="", TFTP_IP="", file_name="", **kwargs
    ) -> list[GetConfigItem] | str:  # Try snmp first
        #
        #
        # See bug NOC-291: http://bt.nocproject.org/browse/NOC-291
        msg = "Not supported on"
        raise self.NotSupportedError(msg)
