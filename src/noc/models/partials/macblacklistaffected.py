# ----------------------------------------------------------------------
# MACBlacklistAffected
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument

# NOC modules
from noc.core.mongo.fields import PlainReferenceField

from ..platform import Platform
from ..vendor import Vendor


class MACBlacklistAffected(EmbeddedDocument):
    vendor = PlainReferenceField(Vendor)
    platform = PlainReferenceField(Platform)

    def __str__(self) -> str:
        if self.platform:
            return f"{self.vendor.name}:{self.platform.name}"
        return self.vendor.name

    def to_json(self) -> dict[str, Any]:  # ty: ignore[incompatible-method-override]
        r = {"vendor__code": self.vendor.code}
        if self.platform:
            r["platform__name"] = self.platform.name
        return r
