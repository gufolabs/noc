# ---------------------------------------------------------------------
# Escalation model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import (
    BinaryField,
    DateTimeField,
    EmbeddedDocumentListField,
    ListField,
    ObjectIdField,
    StringField,
)

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import PlainReferenceField

from .escalationprofile import EscalationProfile
from .partials.escalation_escalationitem import EscalationItem  # noqa: F401
from .servicesummary import ObjectSummaryItem, SummaryItem


class Escalation(ModelIdMixin, Document):
    meta = {
        "collection": "escalations",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["items.alarm", "close_timestamp", "items.0.alarm"],
    }
    _model_id = "fm.Escalation"
    profile: EscalationProfile | None = PlainReferenceField(EscalationProfile)
    timestamp = DateTimeField()
    close_timestamp = DateTimeField()
    # tt_system = PlainReferenceField(TTSystem)
    tt_id = StringField()
    prev_escalation = ObjectIdField()
    items = EmbeddedDocumentListField(EscalationItem)
    # List of group references, if any
    groups = ListField(BinaryField())
    # Escalation summary
    total_objects = EmbeddedDocumentListField(ObjectSummaryItem)
    total_services = EmbeddedDocumentListField(SummaryItem)
    total_subscribers = EmbeddedDocumentListField(SummaryItem)

    def __str__(self) -> str:
        return str(self.id)

    def get_lock_items(self) -> list[str]:
        s: set[str] = set()
        # Add items
        for item in self.items:
            s.add(f"a:{item.alarm}")
        # Add references
        if self.groups:
            for group in self.groups:
                s.add(f"g:{group}")
        return list(s)

    @property
    def leader(self) -> EscalationItem:
        return self.items[0]

    @property
    def consequences(self) -> list[EscalationItem]:
        return self.items[1:]
