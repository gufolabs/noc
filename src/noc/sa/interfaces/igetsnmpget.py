# ---------------------------------------------------------------------
# IGetSNMPGet
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import OIDParameter, StringParameter


class IGetSNMPGet(BaseInterface):
    oid = OIDParameter()
    community_suffix = StringParameter(required=False)
    returns = None | str
