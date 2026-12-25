# ----------------------------------------------------------------------
# DocumentResource API
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from collections.abc import Callable
from http import HTTPStatus
from typing import Any, cast

# Third-party modules
from fastapi import HTTPException
from mongoengine.document import Document
from mongoengine.fields import ReferenceField
from mongoengine.queryset import QuerySet

# NOC modules
from noc.config import config
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField
from noc.core.typing import SupportsGetById
from noc.models import get_model
from noc.models.user import User

from ...models.utils import SummaryItem
from .base import BaseResourceAPI


class DocumentResourceAPI[T: Document](BaseResourceAPI[T]):
    """
    Generic mongoengine-backed REST api.
    """

    model: T

    @classmethod
    def queryset(cls, user: User) -> QuerySet:
        """
        Get django's queryset adjusted to current user
        """
        return cls.model.objects.all()

    def get_total_items(self, user: User, transforms: list[Callable] | None = None) -> int:
        qs = self.queryset(user)
        if transforms:
            for tt in transforms:
                qs = tt(qs)
        return qs.count()

    def get_summary_items(
        self, user: User, field: str, transforms: list[Callable] | None = None
    ) -> list[SummaryItem]:
        """
        Calculate total amount of items, satisfying criteria
        """
        if field not in self.model._fields:
            raise HTTPException(
                status_code=HTTPStatus.UNPROCESSABLE_ENTITY, detail=f"Unknown model field: {field}"
            )
        qs = self.queryset(user)
        if transforms:
            for tt in transforms:
                qs = tt(qs)
        return [
            SummaryItem(id=str(r["_id"]), label=str(r["_id"]), count=int(r["count"]))
            for r in qs.aggregate([{"$group": {"_id": f"${field}", "count": {"$sum": 1}}}])
        ]

    def get_items(
        self,
        user: User,
        sort: list[str],
        limit: int = config.web.max_rest_limit,
        offset: int = 0,
        transforms: list[Callable] | None = None,
    ) -> list[T]:
        # Start from initial restrictions
        qs = self.queryset(user)
        # Then apply transformations passed by query
        if transforms:
            for tt in transforms:
                qs = tt(qs)
        # Then apply sorting order
        qs = qs.order_by(*tuple(sort))
        # Finally, limit to selected frame
        return qs[offset : offset + limit]

    def get_item(self, id: str, user: User) -> T | None:
        return self.queryset(user).filter(pk=id).first()

    def create_item(self, user: User, **kwargs) -> None:
        try:
            self.model(**kwargs).save()
        except Exception as e:
            raise HTTPException(
                status_code=HTTPStatus.UNPROCESSABLE_ENTITY, detail=f"Failed to save: {e}"
            ) from e

    def update_item(self, id: str, user: User, **kwargs) -> None:
        item = self.get_item(id=id, user=user)
        if not item:
            raise HTTPException(status_code=HTTPStatus.NOT_FOUND)
        for k, v in kwargs.items():
            setattr(item, k, v)
        try:
            item.save()
        except Exception as e:
            raise HTTPException(
                status_code=HTTPStatus.UNPROCESSABLE_ENTITY, detail=f"Failed to save: {e}"
            ) from e

    def delete_item(self, id: str, user: User) -> bool:
        item = self.get_item(id=id, user=user)
        if item:
            item.delete()
        return bool(item)

    def add_ref_cleaner(self, name: str, remote: SupportsGetById) -> None:
        def inner(value: dict[str, Any] | None) -> Any | None:
            if not value:
                return None
            if not isinstance(value, dict):
                msg = "Must be dict"
                raise ValueError(msg)
            item = remote.get_by_id(value["id"])
            if not item:
                msg = "Invalid reference"
                raise ValueError(msg)
            return item

        if not hasattr(remote, "get_by_id"):
            msg = f"{self.model.__class__.__name__}.{name} references to {remote.__class__.__name__} without get_by_id() method"
            raise ValueError(msg)
        self.add_cleaner(name, inner)

    def setup_cleaners(self) -> None:
        def ensure_remote(remote: SupportsGetById | str) -> SupportsGetById:
            if isinstance(remote, str):
                return get_model(remote)
            return remote

        for field in self.model._fields.values():
            match field:
                case ForeignKeyField():
                    self.add_ref_cleaner(field.name, ensure_remote(field.document_type))
                case ReferenceField() | PlainReferenceField():
                    # document_type property resolves the str/"self" form to a class
                    self.add_ref_cleaner(
                        field.name, cast("type[DocumentByIdMixin]", field.document_type)
                    )
