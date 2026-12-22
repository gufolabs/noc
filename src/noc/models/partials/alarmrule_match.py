# ---------------------------------------------------------------------
# Match
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    ListField,
    ObjectIdField,
    ReferenceField,
    StringField,
)

# NOC modules
from noc.models.alarmclass import AlarmClass
from noc.models.alarmseverity import AlarmSeverity
from noc.models.label import Label
from noc.models.remotesystem import RemoteSystem


class Match(EmbeddedDocument):
    labels = ListField(StringField())
    exclude_labels = ListField(StringField())
    resource_groups = ListField(ObjectIdField())
    alarm_class: AlarmClass = ReferenceField(AlarmClass)
    severity: AlarmSeverity = ReferenceField(AlarmSeverity, required=False)
    remote_system: RemoteSystem = ReferenceField(RemoteSystem)
    reference_rx = StringField()

    def __str__(self):
        return f"{', '.join(self.labels)}, {self.alarm_class or ''}/{self.reference_rx}"

    def get_labels(self):
        return list(Label.objects.filter(name__in=self.labels))

    def get_match_expr(self) -> dict[str, Any]:
        r = {}
        if self.labels:
            r["labels"] = {"$all": list(self.labels)}
        if self.resource_groups:
            r["service_groups"] = {"$all": [str(x) for x in self.resource_groups]}
        if self.alarm_class:
            r["alarm_class"] = {"$in": [str(self.alarm_class.id)]}
        if self.remote_system:
            r["remote_system"] = {"$in": [str(self.remote_system.id)]}
        if self.severity:
            r["severity"] = {"$gte": self.severity.severity}
        if self.reference_rx:
            r["reference_rx"] = {"$regex": self.reference_rx}
        return r
