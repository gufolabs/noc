# ---------------------------------------------------------------------
# FM Events and Alarms Hierarchy Report
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.http import HttpRequest
from mongoengine.document import Document

# NOC modules
from noc.core.i18n import t
from noc.fm.models.alarmclass import AlarmClass
from noc.fm.models.eventclass import EventClass
from noc.fm.models.eventclassificationrule import EventClassificationRule
from noc.services.web.base.extdocapplication import category_name, category_regex
from noc.services.web.base.reportapplication import ReportApplication


class HierarchyReportAppplication(ReportApplication):
    """
    FM Events and Alarms hierarchy
    """

    title = t("app-title-reporthierarchy")

    def report_html(self, request: HttpRequest, result=None, query=None):
        # Event classes
        ec = []
        ne = 0
        for cc in self.get_categories(EventClass):
            e = EventClass.objects.filter(name__regex=category_regex(cc)).order_by("name")
            if not e:
                continue
            ec.append((len(cc.split(" | ")) * 24, cc, None))
            ec += [(-1, c, EventClassificationRule.objects.filter(event_class=c.id)) for c in e]
            ne += len(e)
        ncr = sum(len(r[2]) if r[2] else 0 for r in ec)
        # Alarm classes
        ac = []
        na = 0
        for cc in self.get_categories(AlarmClass):
            a = AlarmClass.objects.filter(name__regex=category_regex(cc)).order_by("name")
            if not a:
                continue
            ac.append((len(cc.split(" | ")) * 24, cc))
            ac += [(-1, c) for c in a]
            na += len(a)
        return (
            self.get_environment()
            .get_template("data.html.j2")
            .render(event_classes=ec, alarm_classes=ac, ne=ne, na=na, ncr=ncr)
        )

    @staticmethod
    def get_categories(model: type[Document]) -> list[str]:
        """
        Get unique category paths derived from document names

        Args:
            model: Model with name-derived categories

        Returns:
            Sorted list of category paths
        """
        return sorted(
            {category_name(d.name) for d in model.objects.only("name") if d.name}  # type: ignore[attr-defined]
        )
