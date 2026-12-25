# ---------------------------------------------------------------------
# ConnectionMatcher
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    StringField,
)


class ConnectionMatcher(EmbeddedDocument):
    # Matched scope
    scope = StringField()
    # Matching protocol
    protocol = StringField()

    def __str__(self) -> str:
        return f"<ConnectionMatcher {self.scope}:{self.protocol}>"

    @property
    def json_data(self) -> dict[str, Any]:
        return {
            "scope": self.scope,
            "protocol": self.protocol,
        }
