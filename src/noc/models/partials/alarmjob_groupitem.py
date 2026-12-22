# ---------------------------------------------------------------------
# GroupItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    StringField,
)


class GroupItem(EmbeddedDocument):
    reference = StringField()
    id = StringField(required=True)
