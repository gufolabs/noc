# ----------------------------------------------------------------------
# MRAHeader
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
from noc.core.mx import MESSAGE_HEADERS


class MRAHeader(EmbeddedDocument):
    header = StringField(choices=sorted(MESSAGE_HEADERS))
    value = StringField(required=False)
    transparent = BooleanField(default=False)  # For set - headers translate to Consumer

    def __str__(self) -> str:
        return str(self.header)
