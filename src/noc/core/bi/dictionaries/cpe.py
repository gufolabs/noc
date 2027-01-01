# ----------------------------------------------------------------------
# CPE Attributes dictionary
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.clickhouse.fields import StringField
from noc.core.clickhouse.model import DictionaryModel
from noc.core.text import ch_escape
from noc.models.cpestatus import CPEStatus


class CPEAttributes(DictionaryModel):
    class Meta:
        name = "cpe"
        layout = "complex_key_hashed"
        source_model = "sa.CPEStatus"
        primary_key = ("bi_id", "cpe_id")
        incremental_update = True

    cpe_id = StringField()
    interface = StringField()
    local_id = StringField()
    global_id = StringField()
    name = StringField()
    type = StringField()
    vendor = StringField()
    model = StringField()
    version = StringField()
    serial = StringField()
    ip = StringField()
    mac = StringField()
    description = StringField()
    location = StringField()
    distance = StringField()

    @classmethod
    def extract(cls, item: CPEStatus) -> dict[str, Any]:
        return {
            "bi_id": item.managed_object.bi_id if item.managed_object else 0,
            "cpe_id": item.global_id,
            "interface": item.interface,
            "local_id": ch_escape(item.local_id or ""),
            "global_id": ch_escape(item.global_id or ""),
            "name": ch_escape(item.name or ""),
            "type": item.type,
            "vendor": item.vendor,
            "model": ch_escape(item.model or ""),
            "version": item.version,
            "serial": ch_escape(item.serial or ""),
            "ip": item.ip,
            "mac": item.mac,
            "description": ch_escape(item.description or ""),
            "location": ch_escape(item.location or ""),
            "distance": item.distance,
        }
