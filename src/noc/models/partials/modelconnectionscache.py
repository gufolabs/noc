# ---------------------------------------------------------------------
# ModelConnectionsCache
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import ObjectIdField, StringField
from pymongo import DeleteOne, InsertOne

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.models.objectmodel import ObjectModel


class ModelConnectionsCache(ModelIdMixin, Document):
    meta = {
        "collection": "objectconnectionscache",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["model", ("type", "gender")],
    }
    _model_id = "inv.ModelConnectionsCache"
    # Connection type
    type = ObjectIdField()
    gender = StringField(choices=["s", "m", "f"])
    model = ObjectIdField()
    name = StringField()

    @classmethod
    def rebuild(cls) -> None:
        """
        Rebuild cache
        """
        nc = []
        for m in ObjectModel.objects.all():
            nc.extend(
                {"type": c.type.id, "gender": c.gender, "model": m.id, "name": c.name}
                for c in m.connections
            )
        collection = ModelConnectionsCache._get_collection()
        collection.drop()
        if nc:
            collection.insert(nc)

    @classmethod
    def update_for_model(cls, model: ObjectModel) -> None:
        """
        Update connection cache for object model
        Args:
            model: ObjectModel instance
        """
        cache = {}
        collection = ModelConnectionsCache._get_collection()
        for cc in ModelConnectionsCache.objects.filter(model=model.id):
            cache[(cc.type, cc.gender, cc.model, cc.name)] = cc.id
        bulk = []
        for c in model.connections:
            k = (c.type.id, c.gender, model.id, c.name)
            if k in cache:
                del cache[k]
                continue
            bulk.append(
                InsertOne(
                    {"type": c.type.id, "gender": c.gender, "model": model.id, "name": c.name}
                )
            )
        if cache:
            bulk += [DeleteOne({"_id": x}) for x in cache.values()]
        if bulk:
            collection.bulk_write(bulk)
