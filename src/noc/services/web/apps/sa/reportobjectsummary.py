# ---------------------------------------------------------------------
# Objects Summary Report
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress

# Third-party modules
from django import forms
from django.http import HttpRequest

# NOC modules
from noc.core.i18n import t
from noc.models.firmware import Firmware
from noc.models.firmwarepolicy import FirmwarePolicy
from noc.models.platform import Platform
from noc.models.profile import Profile
from noc.models.useraccess import UserAccess
from noc.services.web.base.simplereport import PredefinedReport, SimpleReport, TableColumn
from noc.services.web.base.user import logged_user

report_types = [
    ("profile", t("choice-by-profile")),
    ("domain", t("choice-by-administrative-domain")),
    ("domain-profile", t("choice-by-administrative-domain-and-profile")),
    ("label", t("choice-by-labels")),
    ("platform", t("choice-by-platform")),
    ("version", t("choice-by-version")),
]

fp_map = {
    "r": "Recommended",
    "a": "Acceptable",
    "n": "Not recommended",
    "d": "Denied",
}


class ReportForm(forms.Form):
    report_type = forms.ChoiceField(label=t("label-report-type"), choices=report_types)


class ReportObjectsSummary(SimpleReport):
    title = t("app-title-sa-reportobjectsummary")
    form = ReportForm
    predefined_reports = {
        "profile": PredefinedReport(
            t("title-managed-objects-summary-profile"), {"report_type": "profile"}
        ),
        "domain": PredefinedReport(
            t("title-managed-objects-summary-domain"), {"report_type": "domain"}
        ),
        "domain-profile": PredefinedReport(
            t("title-managed-objects-summary-domain-profile"), {"report_type": "domain-profile"}
        ),
        "label": PredefinedReport(
            t("title-managed-objects-summary-label"), {"report_type": "label"}
        ),
        "platform": PredefinedReport(
            t("title-managed-objects-summary-platform"), {"report_type": "platform"}
        ),
        "version": PredefinedReport(
            t("title-managed-objects-summary-version"), {"report_type": "version"}
        ),
    }

    def get_data(self, request: HttpRequest, report_type=None, **kwargs):
        wr = ("", "")
        # wr_and = ("", "",)
        wr_and2 = ("", "")
        platform = {
            str(p["_id"]): p["name"]
            for p in Platform.objects.all().as_pymongo().scalar("id", "name")
        }
        version = {str(p.id): p for p in Firmware.objects.all()}
        profile = {
            str(p["_id"]): p["name"]
            for p in Profile.objects.all().as_pymongo().scalar("id", "name")
        }

        if not logged_user(request).is_superuser:
            ad = tuple(UserAccess.get_domains(logged_user(request)))
            wr = ("WHERE administrative_domain_id in ", ad)
            # wr_and = ("AND sam.administrative_domain_id in ", ad)
            wr_and2 = ("AND administrative_domain_id in ", ad)
            if len(ad) == 1:
                wr = (f"WHERE administrative_domain_id in ({ad})", "")
                # wr_and = ("AND sam.administrative_domain_id in (%s)" % ad, "")
                wr_and2 = (f"AND administrative_domain_id in ({ad})", "")
        # By Profile
        if report_type == "profile":
            columns = [t("header-profile")]
            query = """SELECT profile,COUNT(*) FROM managedobject
                    {}{} GROUP BY 1 ORDER BY 2 DESC""".format(*wr)
        # By Administrative Domain
        elif report_type == "domain":
            columns = [t("header-administrative-domain-d113be")]
            query = """SELECT a.name,COUNT(*)
                  FROM managedobject o JOIN administrativedomain a ON (o.administrative_domain_id=a.id)
                  {}{}
                  GROUP BY 1
                  ORDER BY 2 DESC""".format(*wr)
        # By Profile and Administrative Domains
        elif report_type == "domain-profile":
            columns = [t("header-administrative-domain-d113be"), t("header-profile")]
            query = """SELECT d.name,profile,COUNT(*)
                    FROM managedobject o JOIN administrativedomain d ON (o.administrative_domain_id=d.id)
                    {}{}
                    GROUP BY 1,2
                    """.format(*wr)
        # By Labels
        elif report_type == "label":
            columns = [t("header-label")]
            query = """
              SELECT t.label, COUNT(*)
              FROM (
                SELECT unnest(labels) AS label
                FROM managedobject
                WHERE
                  labels IS NOT NULL
                  {}{}
                  AND array_length(labels, 1) > 0
                ) t
              GROUP BY 1
              ORDER BY 2 DESC;
            """.format(*wr_and2)
        elif report_type == "platform":
            columns = [t("header-platform"), t("header-profile")]
            query = """select sam.profile, sam.platform, COUNT(platform)
                    from managedobject sam {}{} group by 1,2 order by count(platform) desc;""".format(
                *wr
            )

        elif report_type == "version":
            columns = [t("header-profile"), t("header-version"), t("header-firmware-policy")]
            query = """select sam.profile, sam.version, COUNT(version)
                    from managedobject sam {}{} group by 1,2 order by count(version) desc;""".format(
                *wr
            )

        else:
            msg = f"Invalid report type: {report_type}"
            raise Exception(msg)
        for r, rt in report_types:
            if r == report_type:
                title = self.title + ": " + rt
                break
        columns.append(
            TableColumn(t("header-quantity"), align="right", total="sum", format="integer")
        )

        cursor = self.cursor()
        cursor.execute(query, ())
        data = []
        for c in cursor.fetchall():
            if report_type == "profile":
                data.append((profile.get(c[0]), c[1]))
            elif report_type == "domain-profile":
                data.append((c[0], profile.get(c[1]), c[2]))
            elif report_type == "platform":
                data.append((profile.get(c[0]), platform.get(c[1]), c[2]))
            elif report_type == "version":
                fw, fps = version.get(c[1]), None
                if fw:
                    with suppress(ValueError):
                        fps = FirmwarePolicy.get_status(fw)
                data.append((profile.get(c[0]), fw, fp_map.get(fps or "", fps or ""), c[2]))
            else:
                data.append(c)

        return self.from_dataset(title=title, columns=columns, data=data, enumerate=True)
