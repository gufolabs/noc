# ---------------------------------------------------------------------
# IGetDiscoveryCustom
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import Parameter


class IGetDiscoveryCustom(BaseInterface):
    instance = Parameter()
    managed_object = Parameter()
    returns = dict[str, Any]
