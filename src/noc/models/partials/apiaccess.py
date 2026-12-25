# ----------------------------------------------------------------------
# APIAccess
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import StringField


class APIAccess(EmbeddedDocument):
    # Api name
    api = StringField()
    # Additional API role, * for wildcard
    role = StringField()

    def __str__(self) -> str:
        return f"{self.api}:{self.role}"
