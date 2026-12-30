# ----------------------------------------------------------------------
# Interface Description dictionary
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.clickhouse.fields import StringField, UInt64Field
from noc.core.clickhouse.model import DictionaryModel
from noc.core.text import ch_escape
from noc.models.subinterface import SubInterface


class InterfaceDescription(DictionaryModel):
    class Meta:
        name = "interfacedescription"
        layout = "complex_key_hashed"
        source_model = "inv.SubInterface"
        primary_key = ("bi_id", "name")
        incremental_update = True

    name = StringField()
    description = StringField()
    service = UInt64Field()

    @classmethod
    def extract(cls, item: SubInterface) -> dict[str, Any]:
        return {
            "bi_id": item.managed_object.bi_id if item.managed_object else 0,
            "name": item.name,
            "description": ch_escape(item.description or ""),
            "service": item.service.bi_id if item.service else 0,
        }
