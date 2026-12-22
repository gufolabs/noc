# ----------------------------------------------------------------------
# GroupItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField
from noc.models.resourcegroup import ResourceGroup


class GroupItem(EmbeddedDocument):
    group: ResourceGroup = PlainReferenceField(ResourceGroup, required=True)
    action = StringField(
        choices=[("allow", "Allow"), ("deny", "Deny"), ("set", "Set")], default="allow"
    )
    as_client = BooleanField(default=False)
    as_service = BooleanField(default=True)
