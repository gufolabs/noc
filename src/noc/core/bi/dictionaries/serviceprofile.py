# ----------------------------------------------------------------------
# Interface Profile dictionary
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.clickhouse.fields import StringField
from noc.core.clickhouse.model import DictionaryModel
from noc.models.serviceprofile import ServiceProfile as ServiceProfileModel


class ServiceProfile(DictionaryModel):
    class Meta:
        name = "serviceprofile"
        layout = "hashed"
        source_model = "sa.ServiceProfile"
        incremental_update = True

    id = StringField()
    name = StringField()
    description = StringField()
    glyph = StringField()

    @classmethod
    def extract(cls, item: ServiceProfileModel) -> dict[str, Any]:
        return {
            "id": str(item.id),
            "name": item.name,
            "description": item.description or "",
            "glyph": item.glyph or "",
        }
