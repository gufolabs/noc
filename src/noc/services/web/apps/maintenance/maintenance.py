# ---------------------------------------------------------------------
# maintenance.maintenance application
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
import orjson
from django.http import HttpRequest
from mongoengine.queryset.visitor import Q

# NOC modules
from noc.core.i18n import t
from noc.models.label import Label
from noc.models.maintenance import (
    Maintenance,
    MaintenanceObject,
    MaintenanceSegment,
)
from noc.models.managedobject import ManagedObject
from noc.models.profile import Profile
from noc.models.useraccess import UserAccess
from noc.services.web.base.extdocapplication import ExtDocApplication, api
from noc.services.web.base.user import logged_user


class MaintenanceApplication(ExtDocApplication):
    """
    Maintenance application
    """

    title = t("app-title-maintenance")
    menu = t("nav-maintenance")
    model = Maintenance
    query_condition = "icontains"
    query_fields = ["subject"]

    def queryset(self, request: HttpRequest, query=None):
        """
        Filter records for lookup
        """
        qs = super().queryset(request)
        user = logged_user(request)
        if not user.is_superuser:
            user_ads = UserAccess.get_domains(user)
            qs = qs.filter(Q(administrative_domain=[]) | Q(administrative_domain__in=user_ads))
        if query and self.query_fields:
            q = qs.filter(self.get_Q(request, query))
            if q:
                return q
            sq = ManagedObject.get_search_Q(query)
            if sq:
                obj = ManagedObject.objects.filter(sq)
            else:
                obj = ManagedObject.objects.filter(
                    name__contains=query, affected_maintenances__isnull=False
                )
            if obj:
                for o in obj:
                    data = (am for am in o.affected_maintenances)
                return Maintenance.objects.filter(id__in=list(data))
            return qs.filter(type=None)
        return qs

    @api.post(r"^(?P<id>[a-z0-9]{24})/add/", access="update")
    def api_add(self, request: HttpRequest, id):
        body = orjson.loads(request.body)
        o = self.model.objects.filter(**{self.pk: id}).first()
        if body["mode"] == "Object":
            for mo in body["elements"]:
                mai = MaintenanceObject(object=mo.get("object"))
                if ManagedObject.objects.filter(
                    id=mo.get("object"), affected_maintenances__has_key=id
                ).first():
                    continue
                if mai not in o.direct_objects:
                    o.direct_objects.append(mai)
            o.save()
        if body["mode"] == "Segment":
            for seg in body["elements"]:
                mas = MaintenanceSegment(object=seg.get("segment"))
                if mas not in o.direct_segments:
                    o.direct_segments.append(mas)
            o.save()
        return self.response({"result": "Add object"}, status=self.OK)

    @staticmethod
    def _profile_name(profile) -> str:
        p = Profile.get_by_id(profile)
        return p.name if p is not None else ""

    @api.get("(?P<id>[0-9a-f]{24})/objects/", access="read")
    def api_test(self, request: HttpRequest, id):
        r = [
            {
                "id": mo["id"],
                "name": mo["name"],
                "is_managed": mo["is_managed"],
                "profile": self._profile_name(mo["profile"]),
                "address": mo["address"],
                "description": mo["description"],
                "labels": [
                    {
                        "id": ll.name,
                        "is_protected": ll.is_protected,
                        "scope": ll.scope,
                        "name": ll.name,
                        "value": ll.value,
                        "badges": ll.badges,
                        "bg_color1": f"#{ll.bg_color1:06x}",
                        "fg_color1": f"#{ll.fg_color1:06x}",
                        "bg_color2": f"#{ll.bg_color2:06x}",
                        "fg_color2": f"#{ll.fg_color2:06x}",
                    }
                    for ll in Label.objects.filter(name__in=mo["labels"])
                ],
            }
            for mo in ManagedObject.objects.filter(
                is_managed=True, affected_maintenances__has_key=id
            )
            .values("id", "name", "is_managed", "profile", "address", "description", "labels")
            .distinct()
        ]

        out = {"total": len(r), "success": True, "data": r}
        return self.response(out, status=self.OK)

    def instance_to_dict_list(
        self, o: Maintenance, fields=None, nocustom: bool = False
    ) -> dict[str, Any]:
        return {
            "id": str(o.id),
            "description": o.description,
            "contacts": o.contacts,
            "type": str(o.type.id),
            "type__label": o.type.name,
            "stop": o.stop.strftime("%Y-%m-%d %H:%M:%S") if o.stop else "",
            "start": o.start.strftime("%Y-%m-%d %H:%M:%S") if o.start else "",
            "suppress_alarms": o.suppress_alarms,
            "escalate_managed_object": (
                o.escalate_managed_object.id if o.escalate_managed_object else None
            ),
            "escalate_managed_object__label": (
                o.escalate_managed_object.name if o.escalate_managed_object else ""
            ),
            "escalation_policy": o.escalation_policy,
            "escalation_tt": o.escalation_tt or None,
            "is_completed": o.is_completed,
            "direct_objects": [],
            "direct_segments": [],
            "direct_services": [],
            "subject": o.subject,
            "template": o.template.id if o.template else None,
            "template__label": str(o.template) if o.template else "",
            "time_pattern": o.time_pattern.id if o.time_pattern else None,
            "time_pattern__label": o.time_pattern.name if o.time_pattern else "",
        }
