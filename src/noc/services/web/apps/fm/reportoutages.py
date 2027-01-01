# ---------------------------------------------------------------------
# fm.reportoutages
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import datetime as dt
from collections import defaultdict

# Third-party modules
from django import forms
from django.http import HttpRequest
from mongoengine.queryset.visitor import Q

# NOC modules
from noc.core.i18n import t
from noc.models.managedobject import ManagedObject
from noc.models.outage import Outage
from noc.models.useraccess import UserAccess
from noc.services.web.base.simplereport import PredefinedReport, SimpleReport, TableColumn
from noc.services.web.base.user import logged_user


class ReportForm(forms.Form):
    duration = forms.ChoiceField(
        choices=[
            (0, t("choice-range")),
            (86400, t("choice-1-day")),
            (7 * 86400, t("choice-1-week")),
            (30 * 86400, t("choice-1-month")),
        ],
        label=t("label-duration"),
    )
    from_date = forms.CharField(
        widget=forms.TextInput(attrs={"type": "date"}), label=t("label-from-date"), required=False
    )
    to_date = forms.CharField(
        widget=forms.TextInput(attrs={"type": "date"}), label=t("label-to-date"), required=False
    )


class ReportOutagesApplication(SimpleReport):
    title = t("app-title-reportoutages")
    form = ReportForm
    predefined_reports = {
        "1d": PredefinedReport(t("title-outages-1-day"), {"duration": 86400}),
        "7d": PredefinedReport(t("title-outages-7-days"), {"duration": 7 * 86400}),
        "30d": PredefinedReport(t("title-outages-30-day"), {"duration": 30 * 86400}),
    }

    def get_data(self, request: HttpRequest, duration, from_date=None, to_date=None, **kwargs):
        now = dt.datetime.now()
        if not from_date:
            duration = 1
        if int(duration):
            self.logger.info("Use duration\n")
            d = dt.timedelta(seconds=int(duration))
            b = now - d
            q = Q(start__gte=b) | Q(stop__gte=b) | Q(stop__exists=False)
        else:
            b = dt.datetime.strptime(from_date, self.ISO_DATE_MASK)
            q = Q(start__gte=b) | Q(stop__gte=b) | Q(stop__exists=False)
            if to_date:
                if from_date == to_date:
                    t1 = dt.datetime.strptime(to_date, self.ISO_DATE_MASK) + dt.timedelta(1)
                else:
                    t1 = dt.datetime.strptime(to_date, self.ISO_DATE_MASK)
            else:
                t1 = now
            q &= Q(start__lte=t1) | Q(stop__lte=t1)
            d = dt.timedelta(seconds=int((t1 - b).total_seconds()))
        outages = defaultdict(list)
        otime: dict[int | None, float] = defaultdict(int)
        for o in Outage.objects.filter(q):
            start = o.start or b
            stop = o.stop or now
            outages[o.object].append(o)
            otime[o.object] += (stop - start).total_seconds()
        td = d.total_seconds()
        user = logged_user(request)
        if not user.is_superuser:
            for mo in ManagedObject.objects.exclude(
                administrative_domain__in=UserAccess.get_domains(user)
            ):
                if mo.id in otime:
                    otime.pop(mo.id)
        # Load managed objects
        mos = list(otime)
        chunk = 500
        mo = {}
        while mos:
            for o in ManagedObject.objects.filter(id__in=mos[:chunk]):
                mo[o.id] = o
            mos = mos[chunk:]
        r = []
        for o in sorted(otime, key=lambda x: -otime[x]):
            m = mo.get(o)
            if not m:
                continue  # Hanging Outage
            delta = min(td, otime[o])
            downtime = (
                f"{int(delta // 3600 % 24):02}:{int(delta // 60 % 60):02}:{int(delta % 60):02}"
            )
            if delta >= 86400:
                downtime = f"{int(delta // 86400)}d {downtime}"
            if td:
                avail = float(td - delta) * 100 / td
            else:
                avail = 0
            r.append(
                (
                    m.name,
                    m.address,
                    m.profile.name,
                    m.platform.name if m.platform else "",
                    t("status-yes") if m.is_managed else t("status-no"),
                    t("status-yes") if m.get_status() else t("status-no"),
                    downtime,
                    avail,
                    len(outages[o]),
                )
            )

        return self.from_dataset(
            title=self.title,
            columns=[
                t("header-managed-object-62561c"),
                t("header-address"),
                t("header-profile"),
                t("header-platform"),
                TableColumn(t("header-managed"), align="right"),
                TableColumn(t("header-status"), align="right"),
                TableColumn(t("header-downtime"), align="right"),
                TableColumn(t("header-availability"), align="right", format="percent"),
                TableColumn(t("header-downs"), align="right", format="integer"),
            ],
            data=r,
            enumerate=True,
        )
