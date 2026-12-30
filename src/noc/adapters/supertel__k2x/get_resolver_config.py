# ---------------------------------------------------------------------
# Supertel.K2X.get_resolver_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_resolver_config import BaseGetResolverConfig, GetResolverConfig

from .profile import SupertelK2XProfile


class Script(BaseGetResolverConfig[SupertelK2XProfile]):
    name = "Supertel.K2X.get_resolver_config"

    rx_search = re.compile(r"^Default domain:\s+(?P<search>\S+)\s*$", re.MULTILINE)
    rx_nameserver = re.compile(
        r"^Name servers \(Preference order\):\s+(?P<server>.+)\s*$", re.MULTILINE
    )

    def execute(self, **kwargs: Any) -> GetResolverConfig:
        s = self.cli("show hosts").strip()
        r = {"nameservers": []}
        match = self.rx_search.search(s)
        if match:
            search = match.group("search")
            r.update({"domain": search})
            r.update({"search": [search]})
        match = self.rx_nameserver.search(s)
        if match:
            r["nameservers"] += match.group("server").strip().split(" ")
        return cast("GetResolverConfig", r)
