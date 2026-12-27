# ---------------------------------------------------------------------
# inv.reportdiscovery
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django import forms
from django.http import HttpRequest

# NOC modules
from noc.core.i18n import t
from noc.core.profile.loader import GENERIC_PROFILE
from noc.models.interface import Interface
from noc.models.link import Link
from noc.models.managedobject import ManagedObject, ManagedObjectProfile
from noc.models.networksegment import NetworkSegment
from noc.models.platform import Platform
from noc.models.pool import Pool
from noc.models.profile import Profile
from noc.models.useraccess import UserAccess
from noc.services.web.base.simplereport import SimpleReport
from noc.services.web.base.user import logged_user


class ReportDiscoveryTopologyProblemApplication(SimpleReport):
    title = t("app-title-inv-reportdiscoveryproblem")

    def get_form(self):
        class ReportForm(forms.Form):
            pool = forms.ChoiceField(
                label=t("header-managed-objects-pools"),
                required=True,
                choices=[
                    *list(Pool.objects.order_by("name").scalar("id", "name")),
                    (None, "-" * 9),
                ],
            )
            obj_profile = forms.ModelChoiceField(
                label=t("header-managed-objects-profile"),
                required=False,
                queryset=ManagedObjectProfile.objects.order_by("name"),
            )
            available_only = forms.BooleanField(
                label=t("header-managed-objects-profile"),
                required=False,
            )

        return ReportForm

    def get_data(
        self,
        request: HttpRequest,
        pool=None,
        obj_profile=None,
        available_only: bool = False,
        **kwargs,
    ):
        problems = {}  # id -> problem

        mos = ManagedObject.objects.filter(is_managed=True, pool=pool)
        if not logged_user(request).is_superuser:
            mos = mos.filter(administrative_domain__in=UserAccess.get_domains(logged_user(request)))
        if obj_profile:
            # Get all managed objects
            mos = mos.filter(object_profile=obj_profile)
        mos = {
            mo[0]: (mo[1], mo[2], Profile.get_by_id(mo[3]), mo[4], mo[5])
            for mo in mos.values_list("id", "name", "address", "profile", "platform", "segment")
        }
        mos_set = set(mos)
        if available_only:
            statuses = ManagedObject.get_statuses(list(mos_set))
            mos_set = {mo for mo in mos_set if statuses.get(mo)}
        # Get all managed objects with generic profile
        for mo in mos:
            if mos[mo][2] == GENERIC_PROFILE:
                problems[mo] = t("msg-profile-check-failed")
        # Get all managed objects without interfaces
        if_mo = {
            x["_id"]: x.get("managed_object")
            for x in Interface._get_collection().find({}, {"_id": 1, "managed_object": 1})
        }
        for mo in mos_set - set(problems) - set(if_mo.values()):
            problems[mo] = t("msg-no-interfaces")
        # Get all managed objects without links
        linked_mos = set()
        for d in Link._get_collection().find({}):
            for i in d["interfaces"]:
                linked_mos.add(if_mo.get(i))
        for mo in mos_set - set(problems) - linked_mos:
            problems[mo] = t("msg-no-links")
        # Get all managed objects without uplinks
        uplinks = {}
        for mo_id, mo_uplinks in ManagedObject.objects.filter().values_list("id", "uplinks"):
            nu = len(mo_uplinks or [])
            if nu:
                uplinks[mo_id] = nu
        for mo in mos_set - set(problems) - set(uplinks):
            problems[mo] = t("msg-no-uplinks")
        data = []
        for mo_id in problems:
            if mo_id not in mos:
                continue
            name, address, profile, platform, segment = mos[mo_id]
            ns = NetworkSegment.get_by_id(segment) if segment else None
            plat = Platform.get_by_id(platform) if platform else None
            data.append(
                [
                    name,
                    address,
                    profile.name if profile is not None else "",
                    plat.name if plat is not None else "",
                    ns.name if ns else "",
                    problems[mo_id],
                ]
            )
        data = sorted(data)
        return self.from_dataset(
            title=self.title,
            columns=[
                t("header-name"),
                t("header-address"),
                t("header-profile"),
                t("header-platform"),
                t("header-segment-44986c"),
                t("header-problem"),
            ],
            data=data,
            enumerate=True,
        )
