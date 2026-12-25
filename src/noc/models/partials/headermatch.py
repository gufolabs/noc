# ----------------------------------------------------------------------
# HeaderMatch
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    StringField,
)

# NOC modules
from noc.core.mx import MESSAGE_HEADERS


class HeaderMatch(EmbeddedDocument):
    header = StringField(choices=sorted(MESSAGE_HEADERS))
    op = StringField(choices=["==", "!=", "regex"])
    value = StringField()

    def __str__(self) -> str:
        return f"{self.op} {self.header} {self.value}"

    @property
    def is_eq(self) -> bool:
        return self.op == "=="

    @property
    def is_ne(self) -> bool:
        return self.op == "!="

    @property
    def is_re(self) -> bool:
        return self.op == "regex"
