# ---------------------------------------------------------------------
# Match
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from django.db.models.query_utils import Q as d_q
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    ListField,
    ObjectIdField,
    StringField,
)
from mongoengine.queryset.visitor import Q as m_q

# NOC modules
from noc.models.label import Label


class Match(EmbeddedDocument):
    labels = ListField(StringField())
    exclude_labels = ListField(StringField())
    resource_groups = ListField(ObjectIdField())

    def __str__(self):
        r = f"L: [{self.labels}]"
        if self.exclude_labels:
            r += f";EX:{self.exclude_labels}"
        return r

    def clean(self) -> None:
        if not self.labels and not self.exclude_labels and not self.resource_groups:
            raise ValueError

    def get_labels(self):
        return list(Label.objects.filter(name__in=self.labels))

    def get_match_expr(self) -> dict[str, Any]:
        r = {}
        if self.labels:
            r["labels"] = {"$all": list(self.labels)}
        if self.exclude_labels:
            r["labels"] = {"$all_ne": list(self.exclude_labels)}
        if self.resource_groups:
            r["service_groups"] = {"$all": list(self.resource_groups)}
        return r

    def get_q(self):
        """Return instance queryset"""
        q = m_q()
        if self.labels:
            q &= m_q(effective_labels__all=self.labels)
        if self.exclude_labels:
            q &= m_q(effective_labels__nin=self.exclude_labels)
        if self.resource_groups:
            q &= m_q(effective_service_groups__all=self.resource_groups)
        return q

    def get_model_q(self):
        """Return model instance query"""
        q = d_q()
        if self.labels:
            q &= d_q(effective_labels__contains=list(self.labels))
        if self.resource_groups:
            q &= d_q(effective_service_groups__contains=[str(g) for g in self.resource_groups])
        return q
