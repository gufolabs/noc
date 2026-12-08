# ---------------------------------------------------------------------
# IGetSNMPGetNext
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import (
    BooleanParameter,
    IntParameter,
    OIDParameter,
    StringParameter,
)
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import OID


class IGetSNMPGetNext(BaseInterface):
    """SNMP GETNEXT result."""

    oid = OIDParameter()
    community_suffix = StringParameter(required=False)
    bulk = BooleanParameter(default=True)
    min_index = IntParameter(required=False)
    max_index = IntParameter(required=False)

    returns = None | list[tuple[OID, str]]


class BaseGetSNMPGetNext[Q: BaseProfile = BaseProfile](BaseScript[None | list[tuple[OID, str]], Q]):
    """Base class for get_snmp_get_next scripts"""

    def execute(
        self,
        *,
        oid: str,
        community_suffix: str | None = None,
        bulk: bool | None = None,
        min_index: int | None = None,
        max_index: int | None = None,
        **kwargs: Any,
    ) -> list[tuple[OID, str]] | None:
        return super().execute(
            oid=oid,
            community_suffix=community_suffix,
            bulk=bulk,
            min_index=min_index,
            max_index=max_index,
            **kwargs,
        )

    interface = IGetSNMPGetNext
