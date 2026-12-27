# ----------------------------------------------------------------------
# AddressItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    EnumField,
    IntField,
    ListField,
    StringField,
)

# NOC modules
from noc.core.ip import IP, IPv4
from noc.core.models.inputsources import InputSource
from noc.core.mongo.fields import PlainReferenceField

from ..pool import Pool


class AddressItem(EmbeddedDocument):
    pool: Pool = PlainReferenceField(Pool, required=False)
    address: str = StringField(required=True)
    address_bin = IntField()
    is_active = BooleanField(default=True)
    sources: list[InputSource] = ListField(EnumField(InputSource))
    # session

    def clean(self) -> None:
        p = IP.prefix(self.address)
        self.address_bin = p.d if isinstance(p, IPv4) else None
