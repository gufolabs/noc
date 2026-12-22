# ---------------------------------------------------------------------
# main.prefixtable application
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from collections import defaultdict

# Third-party modules
from django.http import HttpRequest

# NOC modules
from noc.core.adapters.base import IPParameter, ListOfParameter, ModelParameter
from noc.core.i18n import t
from noc.models.label import Label
from noc.models.partials.prefixtableprefix import PrefixTablePrefix
from noc.models.prefixtable import PrefixTable
from noc.services.web.base.extmodelapplication import ExtModelApplication, api
from noc.services.web.base.modelinline import ModelInline


class PrefixTableApplication(ExtModelApplication):
    """
    PrefixTable application
    """

    title = t("app-title-prefixtable")
    menu = [t("app-group-setup"), t("nav-prefixtable")]
    model = PrefixTable

    prefixes = ModelInline(PrefixTablePrefix)

    @api.post(
        "^actions/test/$",
        access="update",
        validate={"ids": ListOfParameter(element=ModelParameter(PrefixTable)), "ip": IPParameter()},
    )
    def api_action_test(self, request: HttpRequest, ids, ip):
        return {
            "ip": ip,
            "result": [{"id": pt.id, "name": pt.name, "result": ip in pt} for pt in ids],
        }

    def bulk_field_match_labels(self, data):
        if not data:
            return data
        prefix_filters = (d["id"] for d in data)
        labels = defaultdict(list)
        for ll in Label.objects.filter(match_prefixfilter__prefix_table__in=prefix_filters):
            for pf in ll.match_prefixfilter:
                labels[pf.prefix_table.id].append(
                    {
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
                        ],
                        "scope": pf.scope,
                        "is_persist": True,
                    }
                )
        for row in data:
            row["match_labels"] = labels.get(row["id"], [])
        return data
