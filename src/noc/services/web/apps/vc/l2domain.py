# ----------------------------------------------------------------------
# vc.l2domain application
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from collections import defaultdict

# Third-party modules
from django.db.models import Count

# NOC modules
from noc.core.i18n import t
from noc.models.l2domain import L2Domain
from noc.models.managedobject import ManagedObject
from noc.models.networksegment import NetworkSegment
from noc.services.web.base.extdocapplication import ExtDocApplication
from noc.services.web.base.mixins.state import StateMixin


class L2DomainApplication(StateMixin, ExtDocApplication):
    """
    L2 Domain application
    """

    title = t("app-title-l2domain")
    menu = [t("nav-l2domain")]
    model = L2Domain
    query_fields = ["name", "description"]
    query_condition = "icontains"
    int_query_fields = ["vlan"]

    def bulk_field_count(self, data):
        l2domains = tuple(str(d["id"]) for d in data)
        counts = defaultdict(int)
        for ld, segment, cnt in (
            ManagedObject.get_by_l2_domains(l2domains)
            .values("l2_domain", "segment")
            .annotate(cnt=Count(["l2_domain", "segment"]))
            .values_list("l2_domain", "segment", "cnt")
        ):
            if ld:
                counts[ld] += cnt
                continue
            ns = NetworkSegment.get_by_id(segment)
            if ns is None or ns.l2_domain is None:
                continue
            counts[str(ns.l2_domain.id)] += cnt
        for row in data:
            row["count"] = counts.get(row["id"], 0)
        return data

    def instance_to_dict(self, o, fields=None, nocustom: bool = False):
        r = super().instance_to_dict(o, fields=fields, nocustom=nocustom)
        if not nocustom and "pools" in r:
            for x in r["pools"]:
                x["is_persist"] = False
            for x in o.profile.pools:
                xx = self.instance_to_dict(x, nocustom=True)
                xx["is_persist"] = True
                r["pools"].append(xx)
        return r
