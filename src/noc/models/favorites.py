# ---------------------------------------------------------------------
# Favorites model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import logging
from collections.abc import Iterable
from typing import Any

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import BooleanField, ListField, StringField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField

from .user import User

logger = logging.getLogger(__name__)


class Favorites(ModelIdMixin, Document):
    meta = {
        "collection": "favorites",
        "strict": False,
        "auto_create_index": False,
        "indexes": [("user", "app")],
    }
    _model_id = "main.Favorites"

    user: User | None = ForeignKeyField(User)
    app = StringField()
    favorite_app = BooleanField(default=False)
    favorites = ListField()

    def __str__(self) -> str:
        return f"{self.user.username if self.user else None}:{self.app}"

    @classmethod
    def add_item(cls, user: User, app_id: str, item: Any) -> None:
        fv = Favorites.objects.filter(user=user.id, app=app_id).first()
        if not fv:
            fv = Favorites(user=user.id, app=app_id, favorites=[])
        fi = list(fv.favorites) or []
        if item not in fi:
            logger.info("Setting favorite item %s@%s for user %s", item, app_id, user.username)
            fv.favorites = [*fi, item]
            fv.save()

    @classmethod
    def add_items(cls, user: User, app_id: str, items: Iterable[Any]) -> None:
        fv = Favorites.objects.filter(user=user.id, app=app_id).first()
        if not fv:
            fv = Favorites(user=user.id, app=app_id, favorites=[])
        fi = list(fv.favorites) or []
        current = set(fi)
        to_add = set(items) - current
        if to_add:
            for item in to_add:
                logger.info("Setting favorite item %s@%s for user %s", item, app_id, user.username)
            fv.favorites = fi + list(to_add)
            fv.save()

    @classmethod
    def remove_item(cls, user: User, app_id: str, item: Any) -> None:
        fv = Favorites.objects.filter(user=user.id, app=app_id).first()
        if fv is None:
            return
        fi = list(fv.favorites) or []
        if item and item in fi:
            logger.info("Resetting favorite item %s@%s for user %s", item, app_id, user.username)
            fi.remove(item)
            fv.favorites = fi
            fv.save()

    @classmethod
    def remove_items(cls, user: User, app_id: str, items: Iterable[Any]) -> None:
        fv = Favorites.objects.filter(user=user.id, app=app_id).first()
        if not fv:
            return
        fi = list(fv.favorites) or []
        current = set(fi)
        s_items = set(items)
        to_remove = current.intersection(s_items)
        if to_remove:
            for item in to_remove:
                logger.info(
                    "Resetting favorite item %s@%s for user %s", item, app_id, user.username
                )
            fv.favorites = [item for item in fv.favorites if item not in s_items]
            fv.save()
