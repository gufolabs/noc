# ---------------------------------------------------------------------
# DiagnosticCheck
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    ListField,
    ReferenceField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField

from ..capability import Capability
from ..remotesystem import RemoteSystem


class DiagnosticCheck(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    check = StringField(required=True)
    script = StringField(required=False)
    # Check Context
    address_source = StringField(
        choices=[  # ty: ignore[invalid-argument-type]
            ("D", "Disable"),
            ("O", "Management"),
            ("C", "From Caps"),
            ("M", "Context"),
        ]
    )
    ctx = ListField(StringField(required=True))
    address_caps: Capability | None = ReferenceField(Capability)
    remote_system: RemoteSystem | None = PlainReferenceField(RemoteSystem, required=False)
    include_credential: bool = BooleanField(default=True)

    def __str__(self) -> str:
        if self.include_credential:
            return f"{self.check}:creds;{self.ctx}"
        if self.remote_system:
            return f"{self.check}@{self.remote_system.name}:{self.ctx}"
        return f"{self.check}:{self.ctx}"

    @property
    def json_data(self) -> dict[str, Any]:
        r = {"check": self.check}
        if self.ctx:
            r["ctx"] = self.ctx
        if self.script:
            r["script"] = self.script
        return r
