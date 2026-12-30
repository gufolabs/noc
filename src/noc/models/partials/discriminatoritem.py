# ----------------------------------------------------------------------
# DiscriminatorItem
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
    StringField,
)


class DiscriminatorItem(EmbeddedDocument):
    discriminator = StringField()
    description = StringField(required=False)
    is_required = BooleanField()

    def to_json(self) -> dict[str, Any]:  # ty: ignore[incompatible-method-override]
        r = {"discriminator": self.discriminator, "is_required": self.is_required}
        if self.description:
            r["description"] = self.description
        return r
