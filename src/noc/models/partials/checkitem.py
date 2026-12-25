# ----------------------------------------------------------------------
# CheckItem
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
    BooleanField,
    DateTimeField,
    DictField,
    EnumField,
    StringField,
)

# NOC modules
from noc.core.diagnostic.types import CheckStatus
from noc.core.models.inputsources import InputSource


class CheckItem(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    name: str = StringField(required=True)
    status: bool = BooleanField(required=True)
    args: dict[str, str] = DictField(required=False)
    skipped: bool = BooleanField(default=False)
    expired: dt.datetime | None = DateTimeField(required=False)
    source: InputSource = EnumField(InputSource, required=True, default=InputSource.UNKNOWN)
    error: str | None = StringField(required=False)

    def __str__(self) -> str:
        if not self.args:
            return f"{self.name} = {self.status}"
        arg0 = ";".join(f"{k}={v}" for k, v in self.args.items())
        return f"{self.name}({arg0}) = {self.status}"

    def to_status(self) -> CheckStatus:
        return CheckStatus(
            name=self.name,
            status=self.status,
            skipped=self.skipped,
            error=self.error or None,
            expired=self.expired or None,
            source=self.source,
        )

    @classmethod
    def from_status(cls: type[Self], value: CheckStatus) -> Self:
        """Create Item from diagnostic value"""
        return cls(
            name=value.name,
            status=value.status,
            skipped=value.skipped,
            error=value.error or None,
            expired=value.expired,
            source=value.source,
        )
