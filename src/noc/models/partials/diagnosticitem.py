# ----------------------------------------------------------------------
# DiagnosticItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt
from typing import Self

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    DateTimeField,
    EmbeddedDocumentListField,
    EnumField,
    StringField,
)

# NOC modules
from noc.core.diagnostic.types import DiagnosticState, DiagnosticValue
from noc.models.partials.checkitem import CheckItem


class DiagnosticItem(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    diagnostic = StringField(required=True)
    state: DiagnosticState = EnumField(DiagnosticState, default=DiagnosticState("unknown"))
    checks = EmbeddedDocumentListField(CheckItem)
    reason: str | None = StringField(required=False)
    changed: dt.datetime | None = DateTimeField(required=False)

    def __str__(self):
        return f"{self.diagnostic}: {','.join(c.name for c in self.checks)}; C: {self.changed}"

    def get_value(self) -> DiagnosticValue:
        """Convert to Value"""
        return DiagnosticValue(
            diagnostic=self.diagnostic,
            state=self.state,
            checks=[c.to_status() for c in self.checks or []],
            reason=self.reason or None,
            changed=self.changed,
        )

    @classmethod
    def from_value(cls: type[Self], value: DiagnosticValue) -> Self:
        """Create Item from diagnostic value"""
        return cls(
            diagnostic=value.diagnostic,
            state=value.state,
            checks=[CheckItem.from_status(c) for c in value.checks or []],
            reason=value.reason or None,
            changed=value.changed,
        )
