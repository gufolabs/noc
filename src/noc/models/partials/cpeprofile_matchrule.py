# ----------------------------------------------------------------------
# MatchRule
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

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
from mongoengine.queryset.visitor import Q as m_q

# NOC modules
from noc.models.types.cpeprofile_consts import CPE_TYPES


class MatchRule(EmbeddedDocument):
    dynamic_order = IntField(default=0, min_value=0)
    labels = ListField(StringField())
    resource_groups = ListField(ObjectIdField())
    type = StringField(choices=[(x, x) for x in CPE_TYPES], required=False)

    def __str__(self):
        return ", ".join(self.labels)

    def clean(self) -> None:
        super().clean()
        if not self.resource_groups and not self.labels and not self.type:
            msg = "One of condition must be set"
            raise ValueError(msg)

    def get_q(self):
        """Return instance queryset"""
        q = m_q()
        if self.labels:
            q &= m_q(effective_labels__all=self.labels)
        if self.resource_groups:
            q &= m_q(effective_service_groups__all=self.resource_groups)
        if self.type:
            q &= m_q(type=self.type)
        return q

    def get_match_expr(self) -> dict[str, Any]:
        r = {}
        if self.labels:
            r["labels"] = {"$all": list(self.labels)}
        if self.resource_groups:
            r["service_groups"] = {"$all": list(self.resource_groups)}
        if self.type:
            r["type"] = self.type
        # if self.name_patter:
        #     r["name"] = {"$regex": self.name_patter}
        # if self.description_patter:
        #     r["description"] = {"$regex": self.description_patter}
        return r
