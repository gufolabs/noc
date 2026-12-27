# ---------------------------------------------------------------------
# fm.reportalarmdetail application
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import datetime as dt
from io import BytesIO
from tempfile import TemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile

# Third-party modules
import polars as pl
from django.http import HttpRequest, HttpResponse, HttpResponseBadRequest, HttpResponseNotFound

# NOC modules
from noc.core.adapters.base import IntParameter, ObjectIdParameter, StringParameter
from noc.core.comp import smart_bytes
from noc.core.datasources.base import BaseDataSource, data_source_loader
from noc.core.i18n import t
from noc.models.administrativedomain import AdministrativeDomain
from noc.models.useraccess import UserAccess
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
    name = name.upper()
    if name.startswith("Up") or name.startswith("Down") or name.startswith("-"):
        return 8
    if name.startswith("ADM_PATH"):
        return excel_column_format["ADMIN_DOMAIN"]
    if name in excel_column_format:
        return excel_column_format[name]
    return 15


def get_col_widths(dataframe: pl.DataFrame, index_filed: str | None = None):
    # First we find the maximum length of the index column
    idx_max = 10
    if index_filed:
        idx_max = max([len(str(s)) for s in dataframe[index_filed]] + [len(str(index_filed))])
    # Then, we concatenate this to the max of the lengths
    # of column name and its values for each column, left to right
    return [idx_max] + [
        max([len(str(s)) for s in dataframe[col]] + [len(col)]) for col in dataframe.columns
    ]


class ReportAlarmDetailApplication(ExtApplication):
    menu = t("app-group-reports") + "|" + t("nav-reportalarmdetail")
    title = t("app-title-reportalarmdetail")

    SEGMENT_PATH_DEPTH = 7
    CONTAINER_PATH_DEPTH = 7

    HEADER_ROW = {
        "root_id": t("header-root-id"),
        "from_ts": t("header-from-ts"),
        "to_ts": t("header-to-ts"),
        "duration": t("header-duration-sec"),
        "object_name": t("header-object-name"),
        "object_address": t("header-object-address"),
        "object_hostname": t("header-object-hostname"),
        "object_profile": t("header-object-profile"),
        "object_object_profile": t("header-object-profile"),
        "object_admdomain": t("header-object-admdomain"),
        "object_platform": t("header-object-platform"),
        "object_version": t("header-object-version"),
        "object_project": t("header-object-project"),
        "alarm_class": t("header-alarm-class"),
        "alarm_subject": t("header-alarm-subject"),
        "maintenance": t("header-maintenance-81e0be"),
        "objects": t("header-objects-83ccf1"),
        "subscribers": t("header-subscribers-97ec75"),
        "tt": t("header-tt"),
        "escalation_ts": t("header-escalation-ts"),
        "location": t("header-location-40c332"),
    }

    @api.get(
        "^download/$",
        access="launch",
        validate={
            "from_date": StringParameter(required=False),
            "to_date": StringParameter(required=False),
            "min_duration": IntParameter(required=False),
            "max_duration": IntParameter(required=False),
            "min_objects": IntParameter(required=False),
            "min_subscribers": IntParameter(required=False),
            "source": StringParameter(
                default="both", choices=["active", "both", "archived", "long_archive"]
            ),
            "segment": ObjectIdParameter(required=False),
            "administrative_domain": IntParameter(required=False),
            "resource_group": ObjectIdParameter(required=False),
            "ex_resource_group": StringParameter(required=False),
            "alarm_class": ObjectIdParameter(required=False),
            "subscribers": StringParameter(required=False),
            "ids": StringParameter(required=False),
            "columns": StringParameter(required=False),
            "o_format": StringParameter(choices=["csv", "csv_zip", "xlsx"]),
        },
    )
    def api_report(
        self,
        request: HttpRequest,
        o_format,
        from_date=None,
        to_date=None,
        min_duration: int = 0,
        max_duration: int = 0,
        min_objects: int = 0,
        min_subscribers: int = 0,
        segment=None,
        administrative_domain=None,
        resource_group=None,
        ex_resource_group=None,
        columns=None,
        source: str = "both",
        alarm_class=None,
        subscribers=None,
        ids=None,
        enable_autowidth: bool = False,
    ):
        d_filters = {}
        # To skip specific column:
        # if cc == "alarm_id":
        #     # out_columns.append("alarm_id")
        #     continue
        out_columns = list((columns or "").split(","))

        ads = []
        if administrative_domain:
            ads = AdministrativeDomain.get_nested_ids(administrative_domain)

        if not logged_user(request).is_superuser:
            user_ads = UserAccess.get_domains(logged_user(request))
            if administrative_domain and ads:
                if administrative_domain not in user_ads:
                    ads = list(set(ads) & set(user_ads))
                    if not ads:
                        return HttpResponse(
                            "<html><body>Permission denied: Invalid Administrative Domain</html></body>"
                        )
            else:
                ads = user_ads
        if ids:
            ids = ids.split()
            d_filters["objectids"] = ids
            fd = dt.datetime.now()
            td = None
        elif from_date and to_date:
            fd = dt.datetime.strptime(from_date, "%d.%m.%Y")
            td = dt.datetime.strptime(to_date, "%d.%m.%Y") + dt.timedelta(days=1)
        else:
            return HttpResponseBadRequest(t("msg-one-params-from-date-to-date-or-ids-required"))
        d_filters["start"] = fd
        d_filters["end"] = td
        for name, values in [
            ("min_duration", min_duration),
            ("max_duration", max_duration),
            ("min_objects", min_objects),
            ("min_subscribers", min_subscribers),
            ("segment", segment),
            ("adm_path", ads),
            ("resource_group", resource_group),
            ("ex_resource_group", ex_resource_group),
            ("alarm_class", alarm_class),
            ("subscribers", subscribers),
            ("source", source),
        ]:
            if not values:
                continue
            if values and isinstance(values, list):
                # filters += [{"name": name, "values": values}]
                d_filters[name] = values
            elif values:
                # filters += [{"name": name, "values": [values]}]
                d_filters[name] = [values]
        if source == "long_archive":
            report_ds = "reportdsalarmsbiarchive"
            o_format = "csv_zip"
            if td - fd > dt.timedelta(days=390):
                return HttpResponseBadRequest(
                    t(
                        "label-report-more-than-1-year-not-allowed-if-nedeed-request-it-from-administrator"
                    )
                )
            report: BaseDataSource = data_source_loader.get(report_ds)
            out_columns = [ff.name for ff in report.fields]
        else:
            report_ds = "reportdsalarms"
            report: BaseDataSource = data_source_loader.get(report_ds)
        if not report:
            return HttpResponseNotFound(
                t("msg-report-data-source-not-found", data_source=report_ds)
            )

        data = report.query_sync(fields=out_columns, **d_filters)
        filename = f"alarms_detail_report_{dt.datetime.now().strftime('%Y%m%d')}"
        csv_header = ";".join(self.HEADER_ROW.get(cc, cc) for cc in data.columns) + "\n"
        if o_format == "csv":
            response = HttpResponse(
                csv_header
                + data.write_csv(
                    # header=[self.HEADER_ROW.get(cc, cc) for cc in out_columns],
                    separator=";",
                    quote='"',
                    has_header=False,
                ),
                content_type="text/csv",
            )
            response["Content-Disposition"] = f'attachment; filename="{filename}.csv"'
            return response
        if o_format == "csv_zip":
            response = BytesIO()
            f = TemporaryFile(mode="w+b")
            f.write(
                smart_bytes(
                    csv_header
                    + data.select(out_columns).write_csv(
                        # header=[self.HEADER_ROW.get(cc, cc) for cc in out_columns],
                        # columns=out_columns,
                        separator=";",
                        quote='"',
                        has_header=False,
                    )
                )
            )
            f.seek(0)
            with ZipFile(response, "w", compression=ZIP_DEFLATED) as zf:
                zf.writestr(f"{filename}.csv", f.read())
                zf.filename = f"{filename}.zip"
            response.seek(0)
            response = HttpResponse(response.getvalue(), content_type="application/zip")
            response["Content-Disposition"] = f'attachment; filename="{filename}.zip"'
            return response
        if o_format == "xlsx":
            # Third-party modules
            import xlsxwriter

            response = BytesIO()
            book = xlsxwriter.Workbook(response)
            cf1 = book.add_format({"bottom": 1, "left": 1, "right": 1, "top": 1})
            worksheet = book.add_worksheet("Alarms")
            for cn, col in enumerate(out_columns):
                worksheet.write(0, cn, self.HEADER_ROW.get(col, col), cf1)
            for cn, col in enumerate(out_columns):
                worksheet.write_column(1, cn, data[col], cf1)
            (max_row, _max_col) = data.shape
            worksheet.autofilter(0, 0, max_row, len(out_columns))
            worksheet.freeze_panes(1, 0)
            if enable_autowidth:
                for i, width in enumerate(get_col_widths(data)):
                    worksheet.set_column(i, i, width)
            book.close()
            response.seek(0)
            response = HttpResponse(response, content_type="application/vnd.ms-excel")
            response["Content-Disposition"] = f'attachment; filename="{filename}.xlsx"'
            response.close()
            return response
