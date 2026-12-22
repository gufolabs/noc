# ---------------------------------------------------------------------
# PathItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import EnumField, ListField, StringField

# NOC modules
from noc.models.types.pathitem import PathCode


class PathItem(EmbeddedDocument):
    meta = {"strict": False}

    code = EnumField(PathCode, required=True, db_field="c")
    path = ListField(StringField(), required=True, db_field="p")

    def __str__(self) -> str:
        return f"{self.code.value}: {self.path!s}"
