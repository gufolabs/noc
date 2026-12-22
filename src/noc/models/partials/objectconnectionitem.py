# ---------------------------------------------------------------------
# ObjectConnectionItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField
from noc.models.object import Object


class ObjectConnectionItem(EmbeddedDocument):
    _meta = {"strict": False, "auto_create_index": False}
    # Object reference
    object = PlainReferenceField(Object)
    # Connection name
    name = StringField()

    def __str__(self):
        return f"{self.object}: {self.name}"
