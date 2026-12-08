# ----------------------------------------------------------------------
# Alcatel.7324RU.get_config
# Author: scanbox@gmail.com
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig

from .profile import Alcatel7324RUProfile


class Script(BaseGetConfig[Alcatel7324RUProfile]):
    name = "Alcatel.7324RU.get_config"
