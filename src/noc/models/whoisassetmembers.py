# ---------------------------------------------------------------------
# WhoisASSetMembers model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import ListField, StringField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin


class WhoisASSetMembers(ModelIdMixin, Document):
    """
    as-set -> members lookup
    """

    meta = {"collection": "members", "strict": False, "auto_create_index": False}
    _model_id = "peer.WhoisASSetMembers"

    as_set = StringField(primary_key=True)
    members = ListField(StringField())

    def __str__(self) -> str:
        return self.as_set

    @classmethod
    def lookup(cls, key):
        v = cls.objects.filter(as_set=key.upper()).first()
        if v is None:
            return []
        return v.members

    @classmethod
    def upload(cls, data):
        """
        Replace cache with the new data
        Args:
            data: Dict of asset -> [members]
        Returns:
            Number of inserted records
        """
        c = cls._get_collection()
        c.drop()
        c.insert_many([{"_id": k.upper(), "members": data[k]} for k in data])
        # Implicit reindex
        return cls.objects.count()
