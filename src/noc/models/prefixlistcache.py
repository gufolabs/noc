# ---------------------------------------------------------------------
# Peer module models
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import DateTimeField, EmbeddedDocumentListField, StringField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField

from .partials.prefixlistcacheprefix import PrefixListCachePrefix  # noqa: F401
from .peeringpoint import PeeringPoint


class PrefixListCache(ModelIdMixin, Document):
    """
    Prepared prefix-list cache. Can hold IPv4/IPv6 prefixes at same time.
    Prefixes are stored sorted
    """

    meta = {"collection": "prefix_list_cache", "strict": False, "auto_create_index": False}
    _model_id = "peer.PrefixListCache"

    peering_point: PeeringPoint | None = ForeignKeyField(PeeringPoint)
    name = StringField()
    prefixes = EmbeddedDocumentListField(PrefixListCachePrefix)
    changed = DateTimeField()
    pushed = DateTimeField()

    def __str__(self) -> str:
        if self.peering_point:
            return f" {self.peering_point.hostname}/{self.name}"
        return f" {self.name}"

    def cmp_prefixes(self, prefixes) -> bool:
        """
        Compare cached prefixes with a list of (prefix, min, max)
        """
        return [(c.prefix, c.min, c.max) for c in self.prefixes] == prefixes
