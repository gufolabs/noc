# ---------------------------------------------------------------------
# IGetResolverConfig interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, NotRequired, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import IP


class GetResolverConfig(TypedDict, total=False):
    """DNS resolver configuration.

    Attributes:
        domain: default domain
        search: search domain list
        nameservers: list of name server addresses
    """

    domain: NotRequired[str]
    search: NotRequired[list[str]]
    nameservers: NotRequired[list[IP]]


class IGetResolverConfig(BaseInterface):
    """DNS resolver configuration."""

    returns = GetResolverConfig


class BaseGetResolverConfig[Q: BaseProfile = BaseProfile](BaseScript[GetResolverConfig, Q]):
    """Get the device DNS resolver configuration.

    Result contains the default domain, search domains and
    name servers.
    """

    def execute(self, **kwargs: Any) -> GetResolverConfig:
        return super().execute(**kwargs)

    interface = IGetResolverConfig
