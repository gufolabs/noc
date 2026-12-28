# ----------------------------------------------------------------------
# UsageItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    IntField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField

from ..channel import Channel


class UsageItem(EmbeddedDocument):
    """
    Endpoint usage item.

    Attributes:
        channel: Channel reference.
        discriminator: Optional discriminator, if shared.
        direction: Optional direction code.
    """

    channel = PlainReferenceField(Channel)
    discriminator = StringField(required=False)
    direction = IntField(required=False)

    # NOC convention: partial to_json() returns a dict, not a JSON string
    # ty: ignore[incompatible-method-override]
    def to_json(self) -> dict[str, str]:
        return {
            "channel": str(self.channel.id),
            "channel__label": self.channel.name,
            "name": self.channel.name,
            "discriminator": self.discriminator or "",
        }
