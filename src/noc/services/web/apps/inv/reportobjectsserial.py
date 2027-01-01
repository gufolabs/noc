# ---------------------------------------------------------------------
# ip.reportfilter
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django import forms
from django.http import HttpRequest

# NOC modules
from noc.core.i18n import t
from noc.models.firmware import Firmware
from noc.models.managedobject import ManagedObject
from noc.models.object import Object
from noc.models.platform import Platform
from noc.models.resourcegroup import ResourceGroup
from noc.models.useraccess import UserAccess
from noc.models.vendor import Vendor
from noc.services.web.base.reportdatasources.report_objectattributes import ReportObjectAttributes
from noc.services.web.base.simplereport import SimpleReport
from noc.services.web.base.user import logged_user


class ReportFilterApplication(SimpleReport):
    title = t("app-title-reportobjectsserial")

    def get_form(self):
        class ReportForm(forms.Form):
            resource_group = forms.ChoiceField(
                label=t("header-managed-objects-group-selector"),
                required=True,
                help_text="Group for choice",
                choices=list(ResourceGroup.objects.order_by("name").scalar("id", "name")),
            )

        return ReportForm

    def get_data(self, request: HttpRequest, resource_group=None):
        qs = ManagedObject.objects
        if not logged_user(request).is_superuser:
            qs = ManagedObject.objects.filter(
                administrative_domain__in=UserAccess.get_domains(logged_user(request))
            )

        # Get all managed objects by Group
        if not resource_group:
            return None
        rg = ResourceGroup.get_by_id(resource_group)
        if rg is None:
            return None
        mos_list = qs.filter(effective_service_groups__overlap=ResourceGroup.get_nested_ids(rg))

        columns = [
            t("header-managed-objects"),
            t("header-address"),
            t("header-vendor"),
            t("header-platform"),
            t("header-hw-revision"),
            t("header-sw-version"),
            t("header-serial"),
        ]
        data = []
        mos = {
            x["id"]: x
            for x in mos_list.values("id", "name", "address", "vendor", "platform", "version")
        }
        ra = ReportObjectAttributes(sorted(mos))
        ra = ra.get_dictionary()
        objects_serials = {}
        for o in Object._get_collection().aggregate(
            [
                {
                    "$match": {
                        "data": {
                            "$elemMatch": {"attr": "managed_object", "value": {"$in": list(mos)}}
                        }
                    }
                },
                {
                    "$project": {
                        "data": {
                            "$filter": {
                                "input": "$data",
                                "cond": {"$in": ["$$this.attr", ["serial", "managed_object"]]},
                            }
                        }
                    }
                },
            ]
        ):
            if len(o["data"]) < 2:
                continue
            if o["data"][0]["attr"] == "serial":
                objects_serials[int(o["data"][1]["value"])] = o["data"][0]["value"]
            else:
                objects_serials[int(o["data"][0]["value"])] = o["data"][1]["value"]

        for mo in mos.values():
            platform = Platform.get_by_id(mo["platform"]) if mo.get("platform") else None
            vendor = Vendor.get_by_id(mo["vendor"]) if mo.get("vendor") else None
            version = Firmware.get_by_id(mo["version"]) if mo.get("version") else None
            sn, hw = ra[mo["id"]][:2] if mo["id"] in ra else (None, None)
            if mo["id"] in objects_serials:
                sn = objects_serials[mo["id"]]
            data.append(
                [
                    mo["name"],
                    mo["address"],
                    vendor,
                    platform,
                    hw,
                    version,
                    sn,
                    None,
                ]
            )

        return self.from_dataset(title=self.title, columns=columns, data=data, enumerate=True)
