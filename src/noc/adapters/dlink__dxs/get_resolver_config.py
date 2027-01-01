# ---------------------------------------------------------------------
# DLink.DxS.get_resolver_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_resolver_config import BaseGetResolverConfig, GetResolverConfig

from .profile import DLinkDxSProfile


class Script(BaseGetResolverConfig[DLinkDxSProfile]):
    name = "DLink.DxS.get_resolver_config"
    rx_res = re.compile(r"\s*(?P<server>\d+\S+)")

    def execute(self, **kwargs: Any) -> GetResolverConfig:
        try:
            s = self.cli("show name_server")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        r = {"nameservers": []}
        for l in s.splitlines():
            match = self.rx_res.search(l.strip())
            if match:
                r["nameservers"].append(match.group("server"))
        return cast("GetResolverConfig", r)
