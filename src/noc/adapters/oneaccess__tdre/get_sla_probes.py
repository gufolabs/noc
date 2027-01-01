# ---------------------------------------------------------------------
# OneAccess.TDRE.get_sla_probes
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_sla_probes import BaseGetSLAProbes, GetSLAProbes

from .profile import OneAccessTDREProfile


class Script(BaseGetSLAProbes[OneAccessTDREProfile]):
    name = "OneAccess.TDRE.get_sla_probes"
    cache = True

    rx_probe = re.compile(
        r"^\s+name = \"?(?P<name>.+)\"?\s*\n"
        r"^\s+adminStatus = enabled\s*\n"
        r"^\s+ipAddress = (?P<target>\S+)\s*\n"
        r"^\s+hostName = .+\n"
        r"^\s+source = .+\n"
        r"^\s+tos = \d+\s*\n"
        r"^\s+priority = .+\n"
        r"^\s+protocol = \s*\n"
        r"^\s+{*\n"
        r"^\s+(?P<type>\S+) .+\n"
        r"^\s+}*\n",
        re.MULTILINE,
    )

    TEST_TYPES = {
        "icmp": "icmp-echo",
        "udpEcho": "udp-echo",
        "udpServerPort": "udp-echo",
        "twampLightPort": "twamp",
    }

    def execute(self, **kwargs: Any) -> list[GetSLAProbes]:
        r = []
        self.cli('SELGRP "Edit Configuration"')
        c = self.cli("GET ip/router/qualityMonitor/destinations[]/", cached=True)
        for match in self.rx_probe.finditer(c):
            probe_type = match.group("type")
            if probe_type not in ["icmp", "udpEcho", "udpServerPort", "twampLightPort"]:
                continue
            test = {
                "name": match.group("name"),
                "group": "",
                "type": self.TEST_TYPES[probe_type],
                "target": match.group("target"),
            }
            r.append(test)
        return cast("list[GetSLAProbes]", r)
