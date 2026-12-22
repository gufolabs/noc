# ---------------------------------------------------------------------
# Band
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    EmbeddedDocumentListField,
    EnumField,
    StringField,
)

# NOC modules
from noc.core.reporter.types import (
    ROOT_BAND,
    BandOrientation,
)
from noc.models.partials.query import Query


class Band(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}
    name = StringField()
    parent = StringField()
    orientation: BandOrientation = EnumField(BandOrientation)
    queries = EmbeddedDocumentListField(Query)
    condition_param = StringField(required=False)
    condition_value = StringField(required=False)

    @property
    def is_root(self) -> bool:
        return self.name == ROOT_BAND

    @property
    def json_data(self) -> dict[str, Any]:
        r = {
            "name": self.name,
            "orientation": self.orientation.value,
        }
        if self.parent:
            r["parent"] = self.parent
        if self.queries:
            r["queries"] = [x.json_data for x in self.queries]
        if self.condition_param and self.condition_value:
            r["condition_param"] = self.condition_param
            r["condition_value"] = self.condition_value
        return r
