# ---------------------------------------------------------------------
# Missed MIBs Report
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.clickhouse.connect import connection
from noc.core.i18n import t
from noc.models.eventclass import EventClass
from noc.models.mib import MIB
from noc.services.web.base.simplereport import SimpleReport, TableColumn


class ReportMissedMIBs(SimpleReport):
    title = t("app-title-reportmissedmibs")

    rx_unclassified = re.compile(r"\.\d+$")

    def get_data(self, **kwargs):
        c = EventClass.objects.filter(name="Unknown | SNMP Trap").first()
        d = []
        if c:
            ch = connection()
            for oid, n in ch.execute(
                f"""
                SELECT
                    mapGet(vars, 'trap_oid') AS oid,
                    count()
                FROM events
                WHERE event_class = {c.bi_id}
                    AND mapContains(vars, 'trap_oid')
                    AND ts >= toDateTime(now() - 30 * 86400)
                GROUP BY oid
                """
            ):
                d.append((oid, MIB.get_name(oid), int(n)))
        data = [(o, n, cc) for o, n, cc in d if self.rx_unclassified.search(n)]
        return self.from_dataset(
            title=self.title,
            columns=[
                t("header-oid"),
                t("header-name"),
                TableColumn(t("header-count"), format="integer", align="right", total="sum"),
            ],
            data=data,
        )
