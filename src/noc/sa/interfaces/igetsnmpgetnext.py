# ---------------------------------------------------------------------
# IGetSNMPGetNext
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import BooleanParameter, IntParameter, OIDParameter, StringParameter
from .types import OID


class IGetSNMPGetNext(BaseInterface):
    oid = OIDParameter()
    community_suffix = StringParameter(required=False)
    bulk = BooleanParameter(default=True)
    min_index = IntParameter(required=False)
    max_index = IntParameter(required=False)

    returns = None | list[tuple[OID, str]]
