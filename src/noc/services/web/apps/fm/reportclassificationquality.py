# ---------------------------------------------------------------------
# Classification Quality Report
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.http import HttpRequest

# NOC modules
from noc.core.clickhouse.connect import connection
from noc.core.i18n import t
from noc.models.eventclass import EventClass
from noc.services.web.base.simplereport import SimpleReport, TableColumn


class ReportClassificationQuality(SimpleReport):
    title = t("app-title-reportclassificationquality")

    def get_data(self, request: HttpRequest, **kwargs):
        default_ids = [c.bi_id for c in EventClass.objects.filter(name__startswith="Unknown | ")]
        in_list = ", ".join(str(x) for x in default_ids)
        condition = f"event_class IN ({in_list})" if in_list else "event_class = 0"
        ch = connection()
        count, not_classified = ch.execute(
            f"""
            SELECT
                count(),
                countIf({condition})
            FROM events
            WHERE ts >= toDateTime(now() - 30 * 86400)
            """
        )[0]
        count = int(count)
        not_classified = int(not_classified)
        classified = count - not_classified
        quality = classified * 100 / count if count else 100
        data = [["Events (30 days)", classified, count, quality]]
        return self.from_dataset(
            title=self.title,
            columns=[
                "",
                TableColumn(t("header-classified"), format="integer", align="right"),
                TableColumn(t("header-total"), format="integer", align="right"),
                TableColumn(t("header-quality"), format="percent", align="right"),
            ],
            data=data,
        )
