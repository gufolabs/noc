# ---------------------------------------------------------------------
# fm.reportalarmcomments application
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import csv
import datetime as dt
from contextlib import suppress
from io import BytesIO, TextIOWrapper
from tempfile import TemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile

# Third-party modules
import bson
import xlsxwriter
from django.http import HttpRequest, HttpResponse

# NOC modules
from noc.core.adapters.base import StringParameter
from noc.core.comp import smart_text
from noc.core.i18n import t
from noc.models.activealarm import ActiveAlarm
from noc.models.administrativedomain import AdministrativeDomain
from noc.models.alarmclass import AlarmClass
from noc.models.archivedalarm import ArchivedAlarm
from noc.models.managedobject import ManagedObject
from noc.models.useraccess import UserAccess

# from pymongo import ReadPreference
from noc.services.web.base.extapplication import ExtApplication, api
from noc.services.web.base.user import logged_user


def get_column_width(name):
    excel_column_format = {
        "ID": 6,
        "OBJECT_NAME": 38,
        "OBJECT_STATUS": 10,
        "OBJECT_PROFILE": 17,
        "OBJECT_PLATFORM": 25,
        "AVAIL": 6,
        "ADMIN_DOMAIN": 25,
        "PHYS_INTERFACE_COUNT": 5,
    }
    if name.startswith("Up") or name.startswith("Down") or name.startswith("-"):
        return 8
    if name.startswith("ADM_PATH"):
        return excel_column_format["ADMIN_DOMAIN"]
    if name in excel_column_format:
        return excel_column_format[name]
    return 15


class ReportAlarmCommentsApplication(ExtApplication):
    menu = t("app-group-reports") + "|" + t("nav-reportalarmcomments")
    title = t("app-title-reportalarmcomments")

    @api.get(
        "^download/$",
        access="launch",
        validate={
            "from_date": StringParameter(required=True),
            "to_date": StringParameter(required=True),
            "source": StringParameter(required=True),
            "administrative_domain": StringParameter(required=False),
            "alarm_class": StringParameter(required=False),
            "columns": StringParameter(required=False),
            "o_format": StringParameter(choices=["csv", "csv_zip", "xlsx"]),
        },
    )
    def api_report(
        self,
        request: HttpRequest,
        from_date,
        to_date,
        o_format,
        administrative_domain=None,
        columns=None,
        source: str = "both",
        alarm_class=None,
        enable_autowidth: bool = False,
    ):
        def row(row):
            def qe(v):
                match v:
                    case None:
                        return ""
                    case str():
                        return v
                    case dt.datetime():
                        return v.strftime("%Y-%m-%d %H:%M:%S")
                    case _:
                        return smart_text(v)

            return [qe(x) for x in row]

        def translate_row(row, cmap):
            return [row[i] for i in cmap]

        cols = [
            "id",
            "alarm_class",
            "alarm_from_ts",
            "alarm_to_ts",
            "alarm_tt",
            "object_name",
            "object_address",
            "object_admdomain",
            "log_timestamp",
            "log_source",
            "log_message",
            # "tt",
            # "escalation_ts",
        ]

        header_row = [
            t("header-id"),
            t("header-alarm-class"),
            t("header-alarm-from-ts"),
            t("header-alarm-to-ts"),
            t("header-alarm-tt"),
            t("header-object-name"),
            t("header-object-address"),
            t("header-object-admdomain"),
            t("header-log-timestamp"),
            t("header-log-source"),
            t("header-log-message"),
        ]

        if columns:
            cmap = []
            for c in columns.split(","):
                try:
                    cmap.append(cols.index(c))
                except ValueError:
                    continue
        else:
            cmap = list(range(len(cols)))

        r = [translate_row(header_row, cmap)]
        fd = dt.datetime.strptime(to_date, "%d.%m.%Y") + dt.timedelta(days=1)
        match = {"timestamp": {"$gte": dt.datetime.strptime(from_date, "%d.%m.%Y"), "$lte": fd}}
        mos = ManagedObject.objects.filter()

        ads = []
        if administrative_domain:
            if administrative_domain.isdigit():
                administrative_domain = [int(administrative_domain)]
                ads = AdministrativeDomain.get_nested_ids(administrative_domain[0])

        user = logged_user(request)
        if not user.is_superuser:
            user_ads = UserAccess.get_domains(user)
            if administrative_domain and ads:
                if administrative_domain[0] not in user_ads:
                    ads = list(set(ads) & set(user_ads))
                    if not ads:
                        return HttpResponse(
                            "<html><body>Permission denied: Invalid Administrative Domain</html></body>"
                        )
            else:
                ads = user_ads
        if ads:
            mos = mos.filter(administrative_domain__in=ads)

        # Working if Administrative domain set
        if ads:
            with suppress(bson.errors.InvalidId):
                match["adm_path"] = {"$in": ads}

        def _ad_name(ad_id):
            ad = AdministrativeDomain.get_by_id(ad_id)
            return ad.name if ad is not None else ""

        addr_map = {mo[0]: (mo[1], mo[2]) for mo in mos.values_list("id", "name", "address")}

        # Active Alarms
        coll = ActiveAlarm._get_collection()
        r.extend(
            translate_row(
                row(
                    [
                        smart_text(aa["_id"]),
                        (ac.name if (ac := AlarmClass.get_by_id(aa["alarm_class"])) else ""),
                        aa["timestamp"],
                        "",
                        aa.get("escalation_tt", ""),
                        addr_map[aa["managed_object"]][0],
                        addr_map[aa["managed_object"]][1],
                        _ad_name(aa["adm_path"][-1]),
                        aa["log"]["timestamp"],
                        aa["log"]["source"],
                        aa["log"]["message"],
                    ]
                ),
                cmap,
            )
            for aa in coll.aggregate(
                [
                    {"$match": match},
                    {"$unwind": "$log"},
                    {"$match": {"log.source": {"$exists": True, "$ne": None}}},
                    {
                        "$project": {
                            "timestamp": 1,
                            "managed_object": 1,
                            "alarm_class": 1,
                            "escalation_tt": 1,
                            "adm_path": 1,
                            "log": 1,
                        }
                    },
                    {"$sort": {"_id": 1, "log.timestamp": 1}},
                ]
            )
        )
        # Active Alarms
        coll = ArchivedAlarm._get_collection()
        r.extend(
            translate_row(
                row(
                    [
                        smart_text(aa["_id"]),
                        (ac.name if (ac := AlarmClass.get_by_id(aa["alarm_class"])) else ""),
                        aa["timestamp"],
                        aa["clear_timestamp"],
                        aa.get("escalation_tt", ""),
                        addr_map[aa["managed_object"]][0],
                        addr_map[aa["managed_object"]][1],
                        _ad_name(aa["adm_path"][-1]),
                        aa["log"]["timestamp"],
                        aa["log"]["source"],
                        aa["log"]["message"],
                    ]
                ),
                cmap,
            )
            for aa in coll.aggregate(
                [
                    {"$match": match},
                    {"$unwind": "$log"},
                    {"$match": {"log.source": {"$exists": True}}},
                    {
                        "$project": {
                            "timestamp": 1,
                            "clear_timestamp": 1,
                            "managed_object": 1,
                            "alarm_class": 1,
                            "escalation_tt": 1,
                            "adm_path": 1,
                            "log": 1,
                        }
                    },
                    {"$sort": {"_id": 1, "log.timestamp": 1}},
                ]
            )
        )
        filename = "alarm_comments.csv"
        if o_format == "csv":
            response = HttpResponse(content_type="text/csv")
            response["Content-Disposition"] = f'attachment; filename="{filename}"'
            writer = csv.writer(response)
            writer.writerows(r)
            return response
        if o_format == "csv_zip":
            response = BytesIO()
            f = TextIOWrapper(TemporaryFile(mode="w+b"), encoding="utf-8")
            writer = csv.writer(f, dialect="excel", delimiter=";", quotechar='"')
            writer.writerow(columns)
            writer.writerows(r)
            f.seek(0)
            with ZipFile(response, "w", compression=ZIP_DEFLATED) as zf:
                zf.writestr(filename, f.read())
                zf.filename = f"{filename}.zip"
            # response = HttpResponse(content_type="text/csv")
            response.seek(0)
            response = HttpResponse(response.getvalue(), content_type="application/zip")
            response["Content-Disposition"] = f'attachment; filename="{filename}.zip"'
            return response
        if o_format == "xlsx":
            response = BytesIO()
            wb = xlsxwriter.Workbook(response)
            cf1 = wb.add_format({"bottom": 1, "left": 1, "right": 1, "top": 1})
            ws = wb.add_worksheet("Alarms")
            max_column_data_length = {}
            for rn, x in enumerate(r):
                for cn, c in enumerate(x):
                    if rn and (
                        r[0][cn] not in max_column_data_length
                        or len(str(c)) > max_column_data_length[r[0][cn]]
                    ):
                        max_column_data_length[r[0][cn]] = len(str(c))
                    ws.write(rn, cn, c, cf1)
            ws.autofilter(0, 0, rn, cn)
            ws.freeze_panes(1, 0)
            for cn, c in enumerate(r[0]):
                # Set column width
                width = get_column_width(c)
                if enable_autowidth and width < max_column_data_length[c]:
                    width = max_column_data_length[c]
                ws.set_column(cn, cn, width=width)
            wb.close()
            response.seek(0)
            response = HttpResponse(response.getvalue(), content_type="application/vnd.ms-excel")
            response["Content-Disposition"] = 'attachment; filename="alarm_comments.xlsx"'
            response.close()
            return response
