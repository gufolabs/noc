# ---------------------------------------------------------------------
# inv.networksegment application
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db.models import Count
from django.http import HttpRequest

# NOC modules
from noc.core.i18n import t
from noc.core.middleware.tls import get_user
from noc.core.validators import is_objectid
from noc.models.managedobject import ManagedObject
from noc.models.networksegment import NetworkSegment
from noc.models.useraccess import UserAccess
from noc.services.web.base.extdocapplication import ExtDocApplication, api
from noc.services.web.base.user import logged_user


class NetworkSegmentApplication(ExtDocApplication):
    """
    NetworkSegment application
    """

    title = t("app-title-networksegment")
    menu = [t("app-group-setup"), t("nav-networksegment")]
    model = NetworkSegment
    query_fields = ["name__icontains", "description__icontains"]

    def clean(self, data):
        is_create = not is_objectid(data["id"])
        r = super().clean(data)
        if is_create:
            # Set user Permission whe create NetworkSegment
            user = get_user()
            if not user.is_superuser:
                r["adm_domains"] = UserAccess.get_domains(user)
        return r

    def queryset(self, request: HttpRequest, query=None):
        qs = super().queryset(request, query)
        user = logged_user(request)
        if not user.is_superuser:
            qs = qs.filter(adm_domains__in=UserAccess.get_domains(user))
        return qs

    def instance_to_lookup(self, o, fields=None):
        return {"id": str(o.id), "label": str(o), "has_children": o.has_children}

    def bulk_field_count(self, data):
        segments = [d["id"] for d in data]
        counts = dict(
            ManagedObject.objects.filter(segment__in=segments)
            .values("segment")
            .annotate(cnt=Count("segment"))
            .values_list("segment", "cnt")
        )
        for row in data:
            row["count"] = counts.get(row["id"], 0)
        return data

    @api.get(r"^(?P<id>[0-9a-f]{24})/get_path/$", access="read")
    def api_get_path(self, request: HttpRequest, id):
        o = self.get_object_or_404(NetworkSegment, id=id)
        data = [NetworkSegment.get_by_id(ns) for ns in o.get_path()]
        path = [ns for ns in data if ns is not None]
        return {
            "data": [
                {"level": level + 1, "id": str(p.id), "label": p.name}
                for level, p in enumerate(path)
            ]
        }

    @api.get(r"^(?P<id>[0-9a-f]{24})/effective_settings/$", access="read")
    def api_effective_settings(self, request: HttpRequest, id):
        o = self.get_object_or_404(NetworkSegment, id=id)
        return o.effective_settings
