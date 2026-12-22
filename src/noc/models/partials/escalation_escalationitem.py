# ---------------------------------------------------------------------
# EscalationItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    ObjectIdField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import ForeignKeyField
from noc.models.managedobject import ManagedObject


class EscalationItem(EmbeddedDocument):
    meta = {"strict": False}
    managed_object = ForeignKeyField(ManagedObject)
    alarm = ObjectIdField()
    escalation_status = StringField(
        choices=["new", "maintenance", "exists", "ok", "temp", "fail"], default="new"
    )
    escalation_error = StringField()
    deescalation_status = StringField(
        choices=["active", "skip", "ok", "temp", "fail", "reescalated"], default="active"
    )
    deescalation_error = StringField()
    # Link to existent escalation, when escalation status is EXISTS
    current_escalation = ObjectIdField()
    current_tt_id = StringField()

    def __str__(self) -> str:
        return f"{self.managed_object.name}:{self.alarm}"

    @property
    def is_new(self) -> bool:
        """
        Check if item is new (no escalation attempts)
        """
        return self.escalation_status == "new"

    @property
    def is_already_escalated(self) -> bool:
        """
        Check if item is already escalated
        """
        return self.escalation_status == "exists"

    @property
    def is_maintenance(self) -> bool:
        """
        Check if item is under maintenance
        """
        return self.escalation_status == "maintenance"
