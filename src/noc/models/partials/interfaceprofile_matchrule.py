# ---------------------------------------------------------------------
# MatchRule
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    IntField,
    ListField,
    ObjectIdField,
    StringField,
)

# NOC modules
from noc.models.label import Label


class MatchRule(EmbeddedDocument):
    dynamic_order = IntField(default=0)
    labels = ListField(StringField())
    resource_groups = ListField(ObjectIdField())
    # untagged_vlan_filter: VLANFilter = PlainReferenceField(VLANFilter, required=False)
    # tagged_vlan_filter: VLANFilter = PlainReferenceField(VLANFilter, required=False)
    # prefix_filter = ForeignKeyField(PrefixTable, required=False)
    # name_patter = StringField()
    # description_patter = StringField()

    def get_match_expr(self) -> dict[str, Any]:
        r = {}
        if self.labels:
            r["labels"] = {"$all": list(self.labels)}
        if self.resource_groups:
            r["service_groups"] = {"$all": [str(x) for x in self.resource_groups]}
        # if self.untagged_vlan_filter:
        #     r["untagged_vlan"] = {"$in": self.untagged_vlan_filter.include_vlans}
        # if self.tagged_vlan_filter:
        #     r["tagged_vlans"] = {"$any": self.tagged_vlan_filter.include_vlans}
        # if self.name_patter:
        #     r["name"] = {"$regex": self.name_patter}
        # if self.description_patter:
        #     r["description"] = {"$regex": self.description_patter}
        return r

    def __str__(self):
        return f"{self.dynamic_order}: {', '.join(self.labels)}"

    def get_labels(self):
        return list(Label.objects.filter(name__in=self.labels))
