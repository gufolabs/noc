# ---------------------------------------------------------------------
# Favorites model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import IntField, ListField, StringField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin


class Tag(ModelIdMixin, Document):
    meta = {
        "collection": "tags",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["models"],
    }
    _model_id = "main.Tag"

    tag = StringField(unique=True)
    models = ListField(StringField())
    count = IntField(default=0)

    def __str__(self) -> str:
        return str(self.tag)

    @classmethod
    def register_tag(cls, tag, model) -> None:
        """
        Register new tag occurence
        Args:
            tag: Tag Name
            model: Model for creating tag
        """
        cls._get_collection().update_one(
            {"tag": tag}, {"$addToSet": {"models": model}, "$inc": {"count": 1}}, upsert=True
        )

    @classmethod
    def unregister_tag(cls, tag, model) -> None:
        """
        Unregister tag occurence
        Args:
            tag: Tag Name
            model: Model for creating tag
        """
        cls._get_collection().update_one(
            {"tag": tag}, {"$addToSet": {"models": model}, "$inc": {"count": -1}}, upsert=True
        )
        # @todo Remove Tag if count <= 0
