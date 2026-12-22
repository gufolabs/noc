# ---------------------------------------------------------------------
# Query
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


class Query(EmbeddedDocument):
    datasource = StringField()
    ds_query = StringField()
    json = StringField()

    @property
    def json_data(self) -> dict[str, Any]:
        r = {}
        if self.datasource:
            r["datasource"] = self.datasource
        if self.ds_query:
            r["ds_query"] = self.ds_query
        if self.datasource:
            r["json"] = self.json
        return r
