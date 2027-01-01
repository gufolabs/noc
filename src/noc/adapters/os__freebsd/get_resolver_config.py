# ---------------------------------------------------------------------
# OS.FreeBSD.get_resolver_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_resolver_config import BaseGetResolverConfig, GetResolverConfig

from .profile import OSFreeBSDProfile


class Script(BaseGetResolverConfig[OSFreeBSDProfile]):
    name = "OS.FreeBSD.get_resolver_config"
    rx_domain = re.compile(r"^\s*domain\s+(?P<domain>\S+)")
    rx_search = re.compile(r"^\s*search\s+(?P<search>.+)")
    rx_nameserver = re.compile(r"^\s*nameserver\s+(?P<server>\S+)")

    def execute(self, **kwargs: Any) -> GetResolverConfig:
        try:
            s = self.cli("cat /etc/resolv.conf")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        r = {"nameservers": []}
        for l in s.splitlines():
            match = self.rx_domain.search(l.strip())
            if match:
                r.update({"domain": match.group("domain")})
            match = self.rx_search.search(l.strip())
            if match:
                r.update({"search": match.group("search").split()})
            match = self.rx_nameserver.search(l.strip())
            if match:
                r["nameservers"].append(match.group("server"))
        return cast("GetResolverConfig", r)
