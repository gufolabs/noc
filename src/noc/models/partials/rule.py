# ---------------------------------------------------------------------
# Rule
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import StringField


class Rule(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}
    match_type = StringField()
    match_connection = StringField()
    scope = StringField()
    target_type = StringField()
    target_number = StringField()
    target_connection = StringField()

    def __str__(self) -> str:
        return f"{self.match_type}:{self.match_connection} -({self.scope})-> {self.target_type} {self.target_number}:{self.target_connection}"

    def __eq__(self, other):
        return (
            self.match_type == other.match_type
            and self.match_connection == other.match_connection
            and self.scope == other.scope
            and self.target_type == other.target_type
            and self.target_number == other.target_number
            and self.target_connection == other.target_connection
        )

    @property
    def json_data(self) -> dict[str, Any]:
        return {
            "match_type": self.match_type,
            "match_connection": self.match_connection,
            "scope": self.scope,
            "target_type": self.target_type,
            "target_number": self.target_number,
            "target_connection": self.target_connection,
        }
