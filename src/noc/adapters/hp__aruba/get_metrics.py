# ---------------------------------------------------------------------
# HP.Aruba.get_metrics
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_metrics import Script as GetMetricsScript
from noc.adapters.generic__host.get_metrics import metrics
from noc.core.adapters.get_metrics import IGetMetrics
from noc.core.mib import mib


class Script(GetMetricsScript):
    name = "HP.Aruba.get_metrics"
    interface = IGetMetrics

    @metrics(
        ["CPU | Usage"],
        has_capability="SNMP | HOST-RESOURCES-MIB | CPU Cores | Idx",
        access="S",
    )
    def get_host_resource_cpu_usage(self, metrics) -> None:
        idx = [
            int(x)
            for x in self.capabilities["SNMP | HOST-RESOURCES-MIB | CPU Cores | Idx"].split(" | ")
        ]
        oids: dict[str, str] = {}
        for x in idx:
            oids[f"name.{x}"] = mib["HOST-RESOURCES-MIB::hrProcessorFrwID", x]
            oids[str(x)] = mib["HOST-RESOURCES-MIB::hrProcessorLoad", x]
        if not oids:
            return
        result = self.snmp.get(oids)
        ts = self.get_ts()
        for x in idx:
            if str(x) not in result:
                continue
            slot = result[f"name.{x}"]
            self.set_metric(
                id=x,
                metric="CPU | Usage",
                value=float(result[str(x)]),
                ts=ts,
                labels=[f"noc::cpu::{slot}.{x}"],
                units="%",
            )
