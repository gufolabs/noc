# ---------------------------------------------------------------------
# ObjectConnectionData
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    StringField,
)


class ObjectConnectionData(EmbeddedDocument):
    # Connection name (from model)
    name = StringField(required=True)
    # Bound interface
    interface_name = StringField(required=True)

    def __str__(self) -> str:
        return str(self.name)
