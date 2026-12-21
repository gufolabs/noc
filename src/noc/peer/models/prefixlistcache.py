# ---------------------------------------------------------------------
# Peer module models
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document, EmbeddedDocument
from mongoengine.fields import DateTimeField, EmbeddedDocumentListField, IntField, StringField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField

from .peeringpoint import PeeringPoint


class PrefixListCachePrefix(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    prefix = StringField(required=True)
    min = IntField(required=True)
    max = IntField(required=True)

    def __str__(self):
        return self.prefix


class PrefixListCache(ModelIdMixin, Document):
    """
    Prepared prefix-list cache. Can hold IPv4/IPv6 prefixes at same time.
    Prefixes are stored sorted
    """

    meta = {"collection": "prefix_list_cache", "strict": False, "auto_create_index": False}
    _model_id = "peer.PrefixListCache"

    peering_point = ForeignKeyField(PeeringPoint)
    name = StringField()
    prefixes = EmbeddedDocumentListField(PrefixListCachePrefix)
    changed = DateTimeField()
    pushed = DateTimeField()

    def __str__(self):
        return f" {self.peering_point.hostname}/{self.name}"

    def cmp_prefixes(self, prefixes):
        """
        Compare cached prefixes with a list of (prefix, min, max)
        """
        return [(c.prefix, c.min, c.max) for c in self.prefixes] == prefixes
