# ---------------------------------------------------------------------
# IGetDictList interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.interface.base import BaseInterface


class IGetDictList(BaseInterface):
    returns = list[dict[str, Any]]
