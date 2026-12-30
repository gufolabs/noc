# ---------------------------------------------------------------------
# Brocade.CER-ADV.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem

from .profile import BrocadeCERADVProfile


class Script(BaseGetPortchannel[BrocadeCERADVProfile]):
    """
    Brocade.CER-ADV.get_portchannel
    """

    name = "Brocade.CER-ADV.get_portchannel"
    rx_trunk = re.compile(
        "^(?P<name>\\S+)\\s+(?P<type>\\S+)\\s+(?P<deploy>\\S+)\\s+(?P<id>\\d+)\\s+(?P<pri>\\d+\\/\\d+)\\s+(?P<ports>.*)$",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetPortchannelItem]:
        r = []
        rawportlist = []
        st = self.cli("show lag brief")
        for trunk in self.rx_trunk.findall(st):
            self.logger.debug("\nRAWPORTLIST:%s<--", trunk[5])
            rawportlist = trunk[5].split("e ")
            self.logger.debug("%s<--", "\nPORTLIST:".join(map(str, rawportlist)))
            portlist = []
            for port in rawportlist:
                if port:
                    port = port.strip()
                    self.logger.debug("\n   PORT:%s", port)
                    if port.find(" to ") > 0:
                        first = port.split()[0].split("/")[1]
                        last = port.split()[2].split("/")[1]
                        for n in range(int(first), int(last) + 1):
                            self.logger.debug(
                                "\n   ADDING PORT:%s/%s", port.split()[0].split("/")[0], repr(n)
                            )
                            portlist.append(port.split()[0].split("/")[0] + "/" + repr(n))

                    else:
                        self.logger.debug("\n   ADDING PORT:%s", port)
                        portlist.append(port)

            r.append({"interface": trunk[0], "members": portlist, "type": trunk[1]})

        return cast("list[GetPortchannelItem]", r)
