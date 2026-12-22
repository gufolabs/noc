# ----------------------------------------------------------------------
# MigrationItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    ReferenceField,
    StringField,
)

# NOC modules
from noc.models.state import State


class MigrationItem(EmbeddedDocument):
    from_state = ReferenceField(State)
    to_state = ReferenceField(State)
    is_active = BooleanField()
    description = StringField()

    @property
    def json_data(self) -> dict[str, Any]:
        return {
            "from_state__name": self.from_state.name,
            "to_state__name": self.to_state.name,
            "is_active": self.is_active,
            "description": self.description,
        }
