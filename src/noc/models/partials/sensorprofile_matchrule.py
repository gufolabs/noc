# ----------------------------------------------------------------------
# MatchRule
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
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
from noc.core.mongo.fields import PlainReferenceField
from noc.models.measurementunits import MeasurementUnits
from noc.models.remotesystem import RemoteSystem


class MatchRule(EmbeddedDocument):
    dynamic_order = IntField(default=0)
    labels = ListField(StringField())
    resource_groups = ListField(ObjectIdField())
    units = PlainReferenceField(MeasurementUnits)
    remote_system = PlainReferenceField(RemoteSystem)
    name_pattern = StringField()

    def __str__(self):
        return ", ".join(self.labels)

    def get_match_expr(self) -> dict[str, Any]:
        r = {}
        if self.labels:
            r["labels"] = {"$all": list(self.labels)}
        if self.resource_groups:
            r["service_groups"] = {"$all": list(self.resource_groups)}
        if self.remote_system:
            r["remote_system"] = self.remote_system.id
        if self.units:
            r["units"] = self.units
        if self.name_pattern:
            r["name"] = {"$regex": self.name_pattern}
        return r

    def get_q(self):
        """Return instance queryset"""
        q = m_q()
        if self.labels:
            q &= m_q(effective_labels__all=self.labels)
        if self.resource_groups:
            q &= m_q(effective_service_groups__all=self.resource_groups)
        if self.remote_system:
            q &= m_q(remote_system=self.remote_system.id)
        if self.units:
            q &= m_q(units=self.units)
        if self.name_pattern:
            q &= m_q(label=re.compile(self.name_pattern))
        return q
