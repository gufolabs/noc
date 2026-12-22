# ---------------------------------------------------------------------
# NetworkRange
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
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField
from noc.models.pool import Pool


class NetworkRange(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    network = StringField(required=True)  # Range or prefix
    pool = PlainReferenceField(Pool, required=True)
    exclude = BooleanField(default=False)

    @property
    def json_data(self) -> dict[str, Any]:
        return {"network": self.network}
