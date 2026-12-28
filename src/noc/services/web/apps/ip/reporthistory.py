# ---------------------------------------------------------------------
# ip.reporthistory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import datetime as dt
import re

# Third-party modules
from django import forms
from django.utils.html import escape

# NOC modules
from noc.core.i18n import t
from noc.models.audittrail import AuditTrail
from noc.models.ipaddress import IPAddress
from noc.models.prefix import Prefix
from noc.services.web.base.simplereport import SafeString, SectionRow, SimpleReport


class ReportHistoryApplication(SimpleReport):
    title = t("app-title-reporthistory")

    class form(forms.Form):
        days = forms.IntegerField(label=t("label-days"), initial=3)
        date_from = forms.DateField(
            label=t("label-date-from-yyyy-mm-dd"),
            required=False,
            help_text="If empty, the Days parameter will be used",
        )
        date_to = forms.DateField(
            label=t("label-date-to-yyyy-mm-dd"),
            initial=dt.date.today(),
            required=False,
            help_text="If empty, the Days parameter will be used",
        )
        search_ip = forms.CharField(label=t("label-search-by-ip"), required=False)
        search_prefix = forms.CharField(label=t("label-search-by-prefix"), required=False)
        search_user = forms.CharField(label=t("label-search-by-user"), required=False)
        include_prefixes = forms.BooleanField(
            label=t("label-include-prefixes"), required=False, initial=True
        )
        include_addresses = forms.BooleanField(
            label=t("label-include-addresses"), required=False, initial=True
        )

    rx_detail = re.compile(r"^(.+?): (.+?) -> (.+?)$", re.MULTILINE | re.UNICODE)

    MODELS = {"ip.Prefix": Prefix, "ip.Address": IPAddress}

    def format_detail(self, o) -> SafeString:
        r = [m.groups() for m in self.rx_detail.finditer(o)]
        s = "<br/>".join(f"<b>{escape(g[0])}</b>: {escape(g[1])} &rArr; {escape(g[2])}" for g in r)
        return SafeString(s)

    def get_data(
        self,
        days,
        date_from,
        date_to,
        include_prefixes,
        search_ip,
        search_prefix,
        search_user,
        include_addresses,
        **kwargs,
    ):
        scope = []
        if include_prefixes:
            scope.append("ip.Prefix")
        if include_addresses:
            scope.append("ip.Address")
        last = None
        r = []
        if date_from and date_to:
            audit_trail = AuditTrail.objects.filter(
                timestamp__gte=date_from,
                timestamp__lte=date_to + dt.timedelta(days=1),
                model_id__in=scope,
            ).order_by("-timestamp")
        else:
            delta = dt.date.today() - dt.timedelta(days=days)
            audit_trail = AuditTrail.objects.filter(
                timestamp__gte=delta, model_id__in=scope
            ).order_by("-timestamp")
        if search_ip:
            try:
                audit_trail = audit_trail.filter(
                    object=str(IPAddress.objects.get(address=search_ip).id)
                )
            except IPAddress.DoesNotExist:
                audit_trail = audit_trail.none()
        if search_prefix:
            try:
                audit_trail = audit_trail.filter(
                    object=str(Prefix.objects.get(prefix=search_prefix).id)
                )
            except Prefix.DoesNotExist:
                audit_trail = audit_trail.none()
        if search_user:
            audit_trail = audit_trail.filter(user__iexact=search_user)
        for ll in audit_trail:
            d = ll.timestamp.date() if ll.timestamp is not None else None
            if d is None:
                continue
            if d != last:
                last = d
                r.append(SectionRow(d.isoformat()))
            model = self.MODELS[ll.model_id]
            if ll.object:
                try:
                    obj = str(model.objects.get(id=int(ll.object)))
                except model.DoesNotExist:
                    obj = "UNKNOWN?"
            else:
                obj = "?"
            chg = []
            for c in ll.changes:
                if c.old is None and c.new is None:
                    continue
                chg.append(f"{c.field}: {c.old} -> {c.new}")
            r.append(
                (
                    self.to_json(ll.timestamp),
                    ll.user,
                    {"C": "Create", "U": "Modify", "M": "Modify", "D": "Delete"}[ll.op],
                    obj,
                    self.format_detail("\n".join(chg)),
                )
            )

        return self.from_dataset(
            title=self.title,
            columns=[
                t("header-time"),
                t("header-user"),
                t("header-action"),
                t("header-object"),
                t("header-detail"),
            ],
            data=r,
        )
