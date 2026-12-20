# ---------------------------------------------------------------------
# HP.1905.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import HP1905Profile


class Script(BaseGetConfig[HP1905Profile]):
    name = "HP.1905.get_config"

    def execute(
        self, TFTP_root: str = "", TFTP_IP: str = "", file_name: str = "", **kwargs
    ) -> list[GetConfigItem] | str:  # Try snmp first
        #
        #
        # See bug NOC-291: http://bt.nocproject.org/browse/NOC-291
        msg = "Not supported on"
        raise self.NotSupportedError(msg)
