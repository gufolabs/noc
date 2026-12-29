# ----------------------------------------------------------------------
# NetworkSegment dictionary
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.clickhouse.fields import ReferenceField, StringField
from noc.core.clickhouse.model import DictionaryModel
from noc.models.networksegment import NetworkSegment as NetworkSegmentModel


class NetworkSegment(DictionaryModel):
    class Meta:
        name = "networksegment"
        layout = "hashed"
        source_model = "inv.NetworkSegment"
        incremental_update = True

    id = StringField()
    name = StringField()
    parent = ReferenceField("self")

    @classmethod
    def extract(cls, item: NetworkSegmentModel) -> dict[str, Any]:
        return {
            "id": str(item.id),
            "name": item.name,
            "parent": item.parent.bi_id if item.parent else 0,
        }
