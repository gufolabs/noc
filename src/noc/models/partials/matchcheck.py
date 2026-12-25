# ---------------------------------------------------------------------
# MatchCheck
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    IntField,
    StringField,
)


class MatchCheck(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    check = StringField(required=True)
    port = IntField(required=False)
    match_state = StringField(choices=["ok", "fail", "any"], default="any")

    def __str__(self) -> str:
        if self.port:
            return f"{self.check}:{self.port} {self.match_state}"
        return f"{self.check} {self.match_state}"

    def is_match(self, checks: dict[tuple[str, int], bool | None]):
        if (self.check, self.port or 0) not in checks:
            return False
        value = checks[(self.check, self.port or 0)]
        if self.match_state == "ok" and not value:
            return False
        return not (self.match_state == "fail" and value)

    @property
    def json_data(self) -> dict[str, Any]:
        r = {"check": self.check, "match_state": self.match_state}
        if self.port:
            r["port"] = self.port
        return r
