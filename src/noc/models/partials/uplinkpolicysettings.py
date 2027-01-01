# ---------------------------------------------------------------------
# UplinkPolicySettings
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    StringField,
)


class UplinkPolicySettings(EmbeddedDocument):
    method = StringField(
        choices=[  # ty: ignore[invalid-argument-type]
            ("seghier", "Segment Hierarchy"),
            ("molevel", "Object Level"),
            ("seg", "All Segment Objects"),
            ("minaddr", "Lesser Management Address"),
            ("maxaddr", "Greater Management Address"),
        ]
    )
    is_active = BooleanField(default=True)

    def __str__(self) -> str:
        return str(self.method)
