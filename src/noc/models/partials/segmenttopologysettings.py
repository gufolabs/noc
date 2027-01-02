# ---------------------------------------------------------------------
# SegmentTopologySettings
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    StringField,
)


class SegmentTopologySettings(EmbeddedDocument):
    method = StringField(
        choices=[  # ty: ignore[invalid-argument-type]
            # Set by third-party scripts
            ("custom", "Custom ..."),
            # Call handler
            ("handler", "Handler ..."),
            # Builtin methods
            ("cdp", "CDP"),
            ("huawei_ndp", "Huawei NDP"),
            ("lacp", "LACP"),
            ("lldp", "LLDP"),
            ("oam", "OAM"),
            ("rep", "REP"),
            ("stp", "STP"),
            ("udld", "UDLD"),
            ("fdp", "FDP"),
            ("bfd", "BFD"),
            ("mac", "MAC"),
            ("xmac", "xMAC"),
            ("nri", "NRI"),
            ("ifdesc", "Iface Description"),
        ]
    )
    # Custom method name for *custom*
    # or handler for *handler*
    handler = StringField()
    is_active = BooleanField(default=True)

    def __str__(self) -> str:
        return str(self.method)
