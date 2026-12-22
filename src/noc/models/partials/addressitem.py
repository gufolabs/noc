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
from noc.core.ip import IP
from noc.core.mongo.fields import PlainReferenceField
from noc.models.pool import Pool
from noc.models.types.inputsources import InputSource


class AddressItem(EmbeddedDocument):
    pool: Pool = PlainReferenceField(Pool, required=False)
    address: str = StringField(required=True)
    address_bin = IntField()
    is_active = BooleanField(default=True)
    sources: list[InputSource] = ListField(EnumField(InputSource))
    # session

    def clean(self) -> None:
        self.address_bin = IP.prefix(self.address).d
