# ---------------------------------------------------------------------
# fm.reportobjectdetail application
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import csv
import datetime as dt
import logging
from io import BytesIO, TextIOWrapper
from tempfile import TemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile

# Third-party modules
import xlsxwriter
from django.http import HttpRequest, HttpResponse
from pymongo import ReadPreference

# NOC modules
from noc.core.adapters.base import BooleanParameter, StringParameter
from noc.core.i18n import t
from noc.models.administrativedomain import AdministrativeDomain
from noc.models.capability import Capability
from noc.models.discoveryid import DiscoveryID
from noc.models.firmware import Firmware
from noc.models.managedobject import ManagedObject
from noc.models.networksegment import NetworkSegment
from noc.models.platform import Platform
from noc.models.pool import Pool
from noc.models.profile import Profile
from noc.models.project import Project
from noc.models.resourcegroup import ResourceGroup
from noc.models.useraccess import UserAccess
from noc.models.vendor import Vendor
from noc.services.web.base.extapplication import ExtApplication, api
from noc.services.web.base.reportdatasources.base import ReportModelFilter
from noc.services.web.base.reportdatasources.report_container import (
    ReportContainer,
    ReportContainerData,
)
from noc.services.web.base.reportdatasources.report_discoveryresult import ReportDiscoveryResult
from noc.services.web.base.reportdatasources.report_objectattributes import ReportObjectAttributes
from noc.services.web.base.reportdatasources.report_objectconfig import ReportObjectConfig
from noc.services.web.base.reportdatasources.report_objectifacesstatusstat import (
    ReportObjectIfacesStatusStat,
)
from noc.services.web.base.reportdatasources.report_objectifacestypestat import (
    ReportObjectIfacesTypeStat,
)
from noc.services.web.base.reportdatasources.report_objectlinkcount import ReportObjectLinkCount

logger = logging.getLogger(__name__)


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


class ReportAdPath:
    """
    Return AD path
    """

    def __init__(self) -> None:
        self.out = self.load()

    def load(self):
        # Third-party modules
        from django.db import connection

        cursor = connection.cursor()
        cursor.execute(
            """SELECT ad.id, ad.name, r.name, ad2.name
                          FROM administrativedomain r
                          JOIN administrativedomain ad ON ad.parent_id = r.id
                          JOIN administrativedomain ad2 ON r.parent_id = ad2.id;
                """
        )
        return {r[1]: (r[2], r[3]) for r in cursor}

    def __getitem__(self, item):
        return self.out.get(item, [])


class ReportObjectDetailApplication(ExtApplication):
    menu = t("app-group-reports") + "|" + t("nav-reportobjectdetail")
    title = t("app-title-reportobjectdetail")

    SEGMENT_PATH_DEPTH = 7
    CONTAINER_PATH_DEPTH = 7

    def get_report_object(
        self,
        user=None,
        is_managed=None,
        adm=None,
        resource_group=None,
        pool=None,
        segment=None,
        ids=None,
    ):
        assert user is not None
        mos = ManagedObject.objects.filter()
        if user.is_superuser and not adm and not resource_group and not segment:
            mos = ManagedObject.objects.filter()
        if ids:
            mos = ManagedObject.objects.filter(id__in=[ids])
        if is_managed is not None:
            mos = ManagedObject.objects.filter(is_managed=is_managed)
        if pool:
            p = Pool.get_by_name(pool or "default")
            mos = mos.filter(pool=p)
        if not user.is_superuser:
            mos = mos.filter(administrative_domain__in=UserAccess.get_domains(user))
        if adm:
            ads = AdministrativeDomain.get_nested_ids(int(adm))
            mos = mos.filter(administrative_domain__in=ads)
        if resource_group:
            resource_group = ResourceGroup.get_by_id(resource_group)
            mos = mos.filter(
                effective_service_groups__overlap=ResourceGroup.get_nested_ids(resource_group)
            )
        if segment:
            segment = NetworkSegment.objects.filter(id=segment).first()
            if segment:
                mos = mos.filter(segment__in=segment.get_nested_ids())
        return mos

    @api.get(
        "^download/$",
        access="launch",
        validate={
            "administrative_domain": StringParameter(required=False),
            "pool": StringParameter(required=False),
            "segment": StringParameter(required=False),
            "resource_group": StringParameter(required=False),
            "ids": StringParameter(required=False),
            "detail_stat": StringParameter(required=False),
            "is_managed": BooleanParameter(required=False),
            "avail_status": BooleanParameter(required=False),
            "columns": StringParameter(required=False),
            "o_format": StringParameter(choices=["csv", "csv_zip", "xlsx"]),
        },
    )
    def api_report(
        self,
        request: HttpRequest,
        o_format,
        is_managed=None,
        administrative_domain=None,
        resource_group=None,
        pool=None,
        segment=None,
        avail_status: bool = False,
        columns=None,
        ids=None,
        detail_stat=None,
        enable_autowidth: bool = False,
    ):
        columns = columns or ""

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
                        return str(v)

            return [qe(x) for x in row]

        def translate_row(row, cmap):
            return [row[i] for i in cmap]

        type_columns = ["Up/10G", "Up/1G", "Up/100M", "Up/10M", "Down/-", "-"]
        cols = [
            "id",
            "object_name",
            "object_address",
            "object_hostname",
            "object_status",
            "profile_name",
            "object_profile",
            "object_vendor",
            "object_platform",
            "object_attr_hwversion",
            "object_version",
            "object_attr_bootprom",
            "object_serial",
            "object_attr_patch",
            "auth_profile",
            "avail",
            "admin_domain",
            "container",
            "segment",
            "phys_interface_count",
            "link_count",
            "last_config_ts",
            "project",
            # "discovery_problem"
            # "object_tags"
            # "sorted_tags"
            # "object_caps"
            # "interface_type_count"
        ]

        header_row = [
            t("header-id"),
            t("header-object-name"),
            t("header-object-address"),
            t("header-object-hostname"),
            t("header-object-status"),
            t("header-profile-name"),
            t("header-object-profile"),
            t("header-object-vendor"),
            t("header-object-platform"),
            t("header-object-hwversion"),
            t("header-object-version"),
            t("header-object-bootprom"),
            t("header-object-serial"),
            t("header-object-attr-patch"),
            t("header-auth-profile"),
            t("header-avail-059853"),
            t("header-admin-domain-2b0276"),
            t("header-container"),
            t("header-segment-aeb83a"),
            t("header-phys-interface-count"),
            t("header-link-count"),
            t("header-last-config-ts"),
            t("header-project-16eeaf"),
        ]
        # "DISCOVERY_PROBLEM"
        # "ADM_PATH
        # "DISCOVERY_PROBLEM"
        # "OBJECT_TAGS"
        # "SORTED_TAGS"
        # "OBJECT_CAPS"
        # "INTERFACE_TYPE_COUNT"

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
        mos = self.get_report_object(
            request.user, is_managed, administrative_domain, resource_group, pool, segment, ids
        )
        columns_filter = set(columns.split(","))
        mos_id = tuple(mos.order_by("id").values_list("id", flat=True))
        mos_filter = None
        if detail_stat:
            ref = ReportModelFilter()
            ids = list(ref.proccessed(detail_stat).values())
            mos_filter = set(mos_id).intersection(ids[0])
            mos_id = sorted(mos_filter)
        avail = {}
        if "avail" in columns_filter:
            avail = ManagedObject.get_statuses(list(mos_id))
        link_count = iter(ReportObjectLinkCount(mos_id))
        iface_count = iter(ReportObjectIfacesTypeStat(mos_id))
        if "container" in columns_filter:
            container_lookup = iter(ReportContainerData(mos_id))
        else:
            container_lookup = None
        if "object_serial" in columns_filter:
            container_serials = iter(ReportContainer(mos_id))
        else:
            container_serials = None
        if "interface_type_count" in columns_filter:
            iss = iter(ReportObjectIfacesStatusStat(mos_id))
        else:
            iss = None
        if (
            "object_attr_patch" in columns_filter
            or "object_serial" in columns_filter
            or "object_attr_hwversion" in columns_filter
            or "object_attr_bootprom" in columns_filter
        ):
            roa = iter(ReportObjectAttributes(mos_id))
        else:
            roa = None
        hostname_map = {
            val["object"]: val["hostname"]
            for val in DiscoveryID._get_collection()
            .with_options(read_preference=ReadPreference.SECONDARY_PREFERRED)
            .find({"hostname": {"$exists": 1}}, {"object": 1, "hostname": 1})
            .sort("object")
        }
        if "last_config_ts" in columns_filter:
            rc = iter(ReportObjectConfig(mos_id))
        else:
            rc = None
        segment_lookup = {}
        # ccc = iter(ReportObjectCaps(mos_id))
        if "segment" in columns_filter:
            segment_lookup = {
                str(n["_id"]): n["name"]
                for n in NetworkSegment._get_collection().find({}, {"name": 1})
            }
        if "adm_path" in columns_filter:
            ad_path = ReportAdPath()
            r[-1].extend([t("header-adm-path1"), t("header-adm-path1"), t("header-adm-path1")])
        if "interface_type_count" in columns_filter:
            r[-1].extend(type_columns)
        capslist = [
            (str(key), value)
            for key, value in Capability.objects.filter().order_by("name").scalar("id", "name")
        ]
        if "object_caps" in columns_filter:
            r[-1].extend([x for __, x in capslist])
        if "object_labels" in columns_filter:
            r[-1].extend([t("header-object-labels")])
        if "sorted_labels" in columns_filter:
            labels = set()
            for s in (
                ManagedObject.objects.filter()
                .exclude(labels=None)
                .values_list("labels", flat=True)
                .distinct()
            ):
                labels.update(set(s))
            labels_o = sorted([t for t in labels if "{" not in t])
            r[-1].extend(labels_o)
        if "discovery_problem" in columns.split(","):
            discovery_result = ReportDiscoveryResult(mos_id)
            discovery_result.safe_output = True
            discovery_result.unknown_value = ([""] * len(discovery_result.ATTRS),)
            dp_columns = discovery_result.ATTRS
            dp = iter(discovery_result)
            r[-1].extend(dp_columns)
        icount = 0
        l_count = 10000
        self.logger.debug("[%s|reportobjectdetail] Start main Loop", request.user)
        for (
            mo_id,
            name,
            address,
            is_managed,
            sa_profile,
            o_profile,
            auth_profile,
            ad,
            m_segment,
            vendor,
            platform,
            version,
            labels,
            project,
            caps,
        ) in (
            mos.values_list(
                "id",
                "name",
                "address",
                "is_managed",
                "profile",
                "object_profile__name",
                "auth_profile__name",
                "administrative_domain__name",
                "segment",
                "vendor",
                "platform",
                "version",
                "labels",
                "project",
                "caps",
            )
            .order_by("id")
            .iterator()
        ):
            if (mos_filter and mo_id not in mos_filter) or not mos_id:
                continue
            if container_serials:
                mo_serials = next(container_serials)
            else:
                mo_serials = [{}]
            if container_lookup:
                mo_continer = next(container_lookup)
            else:
                mo_continer = ("",)
            if roa:
                serial, hw_ver, boot_prom, patch = next(roa)[0]
            else:
                serial, hw_ver, boot_prom, patch = "", "", "", ""
            project_obj = Project.get_by_id(project) if project else None
            r.append(
                translate_row(
                    row(
                        [
                            mo_id,
                            name,
                            address,
                            hostname_map.get(mo_id, ""),
                            "managed" if is_managed else "unmanaged",
                            Profile.get_by_id(sa_profile),
                            o_profile,
                            Vendor.get_by_id(vendor) if vendor else "",
                            Platform.get_by_id(platform) if platform else "",
                            hw_ver,
                            Firmware.get_by_id(version) if version else "",
                            boot_prom,
                            # Serial
                            mo_serials[0].get("serial", "") or serial,
                            patch or "",
                            auth_profile,
                            {
                                True: t("status-yes"),
                                False: t("status-no"),
                                None: t("status-unknown"),
                            }[avail.get(mo_id, None)],
                            ad,
                            mo_continer[0],
                            # NetworkSegment.get_by_id(m_segment) if m_segment else "",
                            segment_lookup.get(m_segment, "") if segment_lookup else "",
                            next(iface_count)[0],
                            next(link_count)[0],
                            next(rc)[0] if rc else "",
                            project_obj.name if project_obj else "",
                        ]
                    ),
                    cmap,
                )
            )
            if "adm_path" in columns_filter:
                r[-1].extend([ad, *list(ad_path[ad])])
            if "interface_type_count" in columns_filter:
                r[-1].extend(next(iss)[0])
            if "object_caps" in columns_filter:
                caps = {c["capability"]: c["value"] for c in caps}
                r[-1].extend([caps.get(cid) for cid, __ in capslist])
            if "object_labels" in columns_filter:
                r[-1].append(",".join(labels or []))
            if "sorted_labels" in columns_filter:
                out_labels = [""] * len(labels_o)
                try:
                    if labels:
                        for m in labels:
                            out_labels[labels_o.index(m)] = m
                except ValueError:
                    logger.warning("Bad value for tag: %s", m)
                r[-1].extend(out_labels)
            if "discovery_problem" in columns_filter:
                r[-1].extend(next(dp)[0])
            if not icount:
                self.logger.debug("[%s|reportobjectdetail] First chunk", request.user)
            if icount // l_count:
                self.logger.debug(
                    "[%s|reportobjectdetail] Proccessed chunk number %d", request.user, icount
                )
                l_count += 10000
            icount += 1
            # r.append(x)
        self.logger.debug("[%s|reportobjectdetail] End mail loop", request.user)
        filename = f"mo_detail_report_{dt.datetime.now().strftime('%Y%m%d')}"
        if o_format == "csv":
            response = HttpResponse(content_type="text/csv")
            response["Content-Disposition"] = f'attachment; filename="{filename}.csv"'
            writer = csv.writer(response, dialect="excel", delimiter=";", quotechar='"')
            writer.writerows(r)
            return response
        if o_format == "csv_zip":
            response = BytesIO()
            f = TextIOWrapper(TemporaryFile(mode="w+b"), encoding="utf-8")
            writer = csv.writer(f, dialect="excel", delimiter=";", quotechar='"')
            writer.writerows(r)
            f.seek(0)
            with ZipFile(response, "w", compression=ZIP_DEFLATED) as zf:
                zf.writestr(f"{filename}.csv", f.read())
                zf.filename = f"{filename}.csv.zip"
            # response = HttpResponse(content_type="text/csv")
            response.seek(0)
            response = HttpResponse(response.getvalue(), content_type="application/zip")
            response["Content-Disposition"] = f'attachment; filename="{filename}.csv.zip"'
            return response
        if o_format == "xlsx":
            response = BytesIO()
            wb = xlsxwriter.Workbook(response)
            cf1 = wb.add_format({"bottom": 1, "left": 1, "right": 1, "top": 1})
            ws = wb.add_worksheet("Objects")
            max_column_data_length = {}
            for rn, x in enumerate(r):
                for cn, c in enumerate(x):
                    if rn and (
                        r[0][cn] not in max_column_data_length
                        or len(str(c)) > max_column_data_length[r[0][cn]]
                    ):
                        max_column_data_length[r[0][cn]] = len(str(c))
                    ws.write(rn, cn, c, cf1)
            # for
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
            # response = HttpResponse(
            #     content_type="application/x-ms-excel")
            response["Content-Disposition"] = f'attachment; filename="{filename}.xlsx"'
            response.close()
            return response
