# ----------------------------------------------------------------------
# FieldAccess
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import IntField, StringField

# NOC modules
from noc.models.types.modelprotectionprofile_consts import FIELD_PERMISSIONS


class FieldAccess(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}
    name = StringField()
    permission = IntField(choices=[(x, FIELD_PERMISSIONS[x]) for x in FIELD_PERMISSIONS])

    def __str__(self):
        return f"{self.name}:{self.permission}"
