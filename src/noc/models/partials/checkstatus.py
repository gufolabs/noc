# ---------------------------------------------------------------------
# CheckStatus
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    IntField,
    StringField,
)


class CheckStatus(EmbeddedDocument):
    name: str = StringField(required=True)
    port: int = IntField(required=False)
    status: bool = BooleanField(default=True)  # True - OK, False - Fail
    arg0: str | None = StringField(required=False)
    skipped: bool = BooleanField(default=False)
    # data: Dict[str, str] # (for rules check)
    error: str | None = StringField(required=False)  # Description if Fail

    def __hash__(self) -> int:
        return hash((self.name, self.port or 0, self.arg0 or "", self.status))

    def check_condition(self) -> None:
        """ """
