# ----------------------------------------------------------------------
# Eltex.MES24xx.get_metrics
# ----------------------------------------------------------------------
# Copyright (C) 2024-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python Modules
# Python modules
import re

# NOC modules
# NOC Modules
from noc.adapters.generic__host.get_metrics import Script as GetMetricsScript
from noc.adapters.generic__host.get_metrics import metrics
from noc.core.adapters.get_metrics import IGetMetrics
from noc.core.mib import mib


class Script(GetMetricsScript):
    name = "Eltex.MES24xx.get_metrics"
    interface = IGetMetrics
    rx_te = re.compile(r"Te")

    @metrics(
        [
            "Interface | Speed",
        ],
        access="S",  # SNMP version
        volatile=False,
    )
    def get_ifspeed(self, metrics) -> None:
        for iface in metrics:
            ifindex = iface.ifindex
            ilabels = iface.labels

            if self.rx_te.search(ilabels[0]):
                v = self.snmp.get(mib["IF-MIB::ifHighSpeed"], ifindex)
                self.set_metric(
                    id=("Interface | Speed", None),
                    value=v,
                    labels=ilabels,
                    type="gauge",
                    scale=1000000,
                    units="bit/s",
                )
            else:
                v = self.snmp.get(mib["IF-MIB::ifSpeed"], ifindex)
                self.set_metric(
                    id=("Interface | Speed", None),
                    value=v,
                    labels=ilabels,
                    type="gauge",
                    scale=1,
                    units="bit/s",
                )
