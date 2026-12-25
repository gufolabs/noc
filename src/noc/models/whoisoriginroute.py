# ---------------------------------------------------------------------
# WhoisOriginRoute model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import ListField, StringField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin


class WhoisOriginRoute(ModelIdMixin, Document):
    """
    origin -> route
    """

    meta = {"collection": "route", "strict": False, "auto_create_index": False}
    _model_id = "peer.WhoisOriginRoute"

    origin = StringField(primary_key=True)
    routes = ListField(StringField())

    def __str__(self) -> str:
        return self.as_set

    @classmethod
    def lookup(cls, key):
        v = cls.objects.filter(origin=key.upper()).first()
        if v is None:
            return []
        return v.routes

    @classmethod
    def upload(cls, data):
        """
        Replace cache with the new data
        Args:
            data: List of {origin:, routes:}
        Returns:
            Number of inserted records
        """
        c = cls._get_collection()
        c.drop()
        c.insert_many([{"_id": k.upper(), "routes": data[k]} for k in data])
        # Implicit reindex
        return cls.objects.count()
