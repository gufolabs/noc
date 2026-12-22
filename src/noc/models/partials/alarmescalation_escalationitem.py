# ---------------------------------------------------------------------
# EscalationItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    IntField,
    ReferenceField,
)

# NOC modules
from noc.core.mongo.fields import ForeignKeyField
from noc.models.administrativedomain import AdministrativeDomain
from noc.models.notificationgroup import NotificationGroup
from noc.models.resourcegroup import ResourceGroup
from noc.models.template import Template
from noc.models.timepattern import TimePattern


class EscalationItem(EmbeddedDocument):
    # Delay part
    delay = IntField()
    # Match part
    administrative_domain = ForeignKeyField(AdministrativeDomain)
    resource_group = ReferenceField(ResourceGroup)
    time_pattern = ForeignKeyField(TimePattern)
    min_severity = IntField(default=0)
    # Action part
    notification_group = ForeignKeyField(NotificationGroup)
    template = ForeignKeyField(Template)
    clear_template = ForeignKeyField(Template)
    create_tt = BooleanField(default=False)
    promote_group_tt = BooleanField(default=True)
    promote_affected_tt = BooleanField(default=True)
    close_tt = BooleanField(default=False)
    wait_tt = BooleanField(default=False)
    # Stop or continue to next rule
    stop_processing = BooleanField(default=False)
