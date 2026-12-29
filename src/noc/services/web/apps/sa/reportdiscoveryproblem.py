# ---------------------------------------------------------------------
# Failed Scripts Report
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from collections.abc import Iterator
from typing import Any

# Third-party modules
from django import forms
from pymongo import ReadPreference

# NOC modules
from noc.core.i18n import t
from noc.core.mongo.connection import get_db
from noc.models.managedobject import ManagedObject
from noc.models.managedobjectprofile import ManagedObjectProfile
from noc.models.pool import Pool
from noc.models.profile import GENERIC_PROFILE, Profile
from noc.models.resourcegroup import ResourceGroup
from noc.models.useraccess import UserAccess
from noc.services.web.base.simplereport import PredefinedReport, SectionRow, SimpleReport


class ReportDiscoveryProblem:
    """Report for MO links detail"""

    def __init__(self, mos, avail_only=False, match=None) -> None:
        self.mo_ids = list(mos.values_list("id", flat=True))
        if avail_only:
            status = ManagedObject.get_statuses(self.mo_ids)
            self.mo_ids = [s for s in status if status[s]]
        self.mos_pools = [Pool.get_by_id(p) for p in set(mos.values_list("pool", flat=True))]
        self.coll_name = "schedules.discovery.%s"
        # @todo Good way for pipelines fill
        self.pipelines = {}
        self.match = match

    def pipeline(self, match: dict | None = None):
        """
        Generate pipeline for request
        Args:
            match: Match filter
        """
        discovery = "noc.services.discovery.jobs.box.job.BoxDiscoveryJob"
        pipeline = [
            {"$match": {"key": {"$in": self.mo_ids}, "jcls": discovery}},
            {
                "$project": {
                    "j_id": {"$concat": ["discovery-", "$jcls", "-", {"$substr": ["$key", 0, -1]}]},
                    "st": True,
                    "key": True,
                }
            },
            {
                "$lookup": {
                    "from": "joblog",
                    "localField": "j_id",
                    "foreignField": "_id",
                    "as": "job",
                }
            },
            {"$project": {"job.problems": True, "st": True, "key": True}},
        ]
        if self.match:
            # @todo check match
            pipeline.append({"$match": self.match})
        else:
            pipeline.append({"$match": {"job.problems": {"$exists": True, "$ne": {}}}})
        return pipeline

    def __iter__(self) -> Iterator[dict[str, Any]]:
        for p in self.mos_pools:
            if p is None:
                continue
            r = (
                get_db()[self.coll_name % p.name]
                .with_options(read_preference=ReadPreference.SECONDARY_PREFERRED)
                .aggregate(self.pipelines.get(p.name, self.pipeline()))
            )
            yield from r


class ReportFilterApplication(SimpleReport):
    title = t("app-title-sa-reportdiscoveryproblem")

    def get_form(self):
        class ReportForm(forms.Form):
            pool = forms.ChoiceField(
                label=t("header-managed-objects-pool"),
                required=False,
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
            resource_group = forms.ChoiceField(
                label=t("header-managed-objects-group-selector"),
                required=False,
                help_text="Group for choice",
                choices=[
                    *list(ResourceGroup.objects.order_by("name").scalar("id", "name")),
                    (None, "-" * 9),
                ],
            )
            avail_status = forms.BooleanField(
                label=t("label-filter-by-ping-status"), required=False
            )
            profile_check_only = forms.BooleanField(
                label=t("label-profile-check-only"), required=False
            )
            failed_scripts_only = forms.BooleanField(
                label=t("status-failed-discovery-only"), required=False
            )
            filter_pending_links = forms.BooleanField(
                label=t("label-filter-pending-links"), required=False
            )
            filter_none_objects = forms.BooleanField(
                label=t("label-filter-none-problems"), required=False
            )
            filter_view_other = forms.BooleanField(
                label=t("label-show-other-problems"), required=False
            )

        return ReportForm

    @property
    def predefined_reports(self):
        return {
            pname: PredefinedReport(
                t("title-problem-discovery-pool", pool=pname), {"pool": str(pid)}
            )
            for pid, pname in (
                [*list(Pool.objects.order_by("name").scalar("id", "name")), ("", "ALL")]
            )
        }

    def get_data(
        self,
        request,
        pool=None,
        obj_profile=None,
        resource_group=None,
        avail_status=None,
        profile_check_only=None,
        failed_scripts_only=None,
        filter_pending_links=None,
        filter_none_objects=None,
        filter_view_other=None,
        **kwargs,
    ):
        data = []
        match = None
        code_map = {
            "1": "Unknown error",
            "10000": "Unspecified CLI error",
            "10005": "Connection refused",
            "10001": "Authentication failed",
            "10002": "No super command defined",
            "10003": "No super privileges",
            "10004": "SSH Protocol error",
        }

        if pool:
            pool = Pool.get_by_id(pool)
        else:
            pool = Pool.objects.filter()[0]
        if pool is None:
            return data
        data.append(SectionRow(name=f"Report by {pool.name}"))
        if resource_group:
            resource_group = ResourceGroup.get_by_id(resource_group)
            mos = ManagedObject.objects.filter(
                effective_service_groups__overlap=ResourceGroup.get_nested_ids(resource_group)
            )
        else:
            mos = ManagedObject.objects.filter(pool=pool, is_managed=True)
        if not request.user.is_superuser:
            mos = mos.filter(administrative_domain__in=UserAccess.get_domains(request.user))
        if obj_profile:
            mos = mos.filter(object_profile=obj_profile)
        if filter_view_other:
            mnp_in = list(ManagedObjectProfile.objects.filter(enable_ping=False))
            mos = mos.filter(profile=Profile.objects.get(name=GENERIC_PROFILE)).exclude(
                object_profile__in=mnp_in
            )
        if profile_check_only:
            match = {
                "$or": [
                    {"job.problems.suggest_cli": {"$exists": True}},
                    {"job.problems.suggest_snmp": {"$exists": True}},
                    {"job.problems.profile.": {"$regex": "Cannot detect profile"}},
                    {"job.problems.version.": {"$regex": "Remote error code 1000[1234]"}},
                ]
            }
        elif failed_scripts_only:
            match = {
                "$and": [
                    {"job.problems": {"$exists": "true", "$ne": {}}},
                    {"job.problems.suggest_snmp": {"$exists": False}},
                    {"job.problems.suggest_cli": {"$exists": False}},
                ]
            }
        elif filter_view_other:
            match = {"job.problems.suggest_snmp": {"$exists": False}}
        rdp = ReportDiscoveryProblem(mos, avail_only=avail_status, match=match)
        exclude_method = []
        if filter_pending_links:
            exclude_method += ["lldp", "lacp", "cdp", "huawei_ndp"]
        for discovery in rdp:
            mo = ManagedObject.get_by_id(discovery["key"])
            if mo is None:
                continue
            for method in [x for x in discovery["job"][0]["problems"] if x not in exclude_method]:
                problem = discovery["job"][0]["problems"][method]
                if filter_none_objects and not problem:
                    continue
                if isinstance(problem, dict) and "" in problem:
                    problem = problem.get("", "")
                if "Remote error code" in problem:
                    problem = code_map.get(problem.split(" ")[-1], problem)
                if isinstance(problem, str):
                    problem = problem.replace("\n", " ").replace("\r", " ")
                data.append(
                    (
                        mo.name,
                        mo.address,
                        mo.profile.name,
                        mo.administrative_domain.name,
                        t("status-yes") if mo.get_status() else t("status-no"),
                        discovery["st"].strftime("%d.%m.%Y %H:%M") if "st" in discovery else "",
                        method,
                        problem,
                    )
                )
        return self.from_dataset(
            title=self.title,
            columns=[
                t("header-managed-object-62561c"),
                t("header-address"),
                t("header-profile"),
                t("header-administrative-domain-d113be"),
                t("header-avail-389d90"),
                t("header-last-successful-discovery"),
                t("header-discovery"),
                t("header-error"),
            ],
            data=data,
        )
