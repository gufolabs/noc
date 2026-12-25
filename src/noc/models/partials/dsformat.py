# ----------------------------------------------------------------------
# DSFormat
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import BooleanField, StringField

# NOC modules
from noc.core.mongo.fields import PlainReferenceField

from ..handler import Handler


class DSFormat(EmbeddedDocument):
    name = StringField()
    is_active = BooleanField()
    handler = PlainReferenceField(Handler)
    role = StringField()

    def __str__(self) -> str:
        return str(self.name)
