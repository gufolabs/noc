# ---------------------------------------------------------------------
# Profile
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
import threading
import uuid
from collections.abc import Iterator
from pathlib import Path
from typing import ClassVar

# Third-party modules
import cachetools
from mongoengine.document import Document
from mongoengine.fields import StringField, UUIDField

# NOC modules
from noc.core.change.decorator import change
from noc.core.collection.config import CollectionConfig
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.by_name.document import DocumentByNameMixin
from noc.core.model.mixins.collection import CollectionMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.path import safe_json_path
from noc.core.prettyjson import to_json
from noc.core.profile.error import SANoProfileError
from noc.core.profile.loader import GENERIC_PROFILE, loader

id_lock = threading.Lock()


@change
@on_delete_check(
    check=[
        ("inv.Firmware", "profile"),
        ("sa.ActionCommands", "profile"),
        ("sa.ManagedObject", "profile"),
        ("sa.ProfileCheckRule", "profile"),
        ("peer.PeeringPoint", "profile"),
    ]
)
class Profile(
    ModelIdMixin,
    DocumentByNameMixin,
    DocumentByIdMixin,
    DocumentBiSyncMixin,
    CollectionMixin,
    Document,
):
    _model_id = "sa.Profile"
    _name_cache_maxsize: ClassVar[int] = 1000
    meta = {
        "collection": "profiles",
        "strict": False,
        "auto_create_index": False,
    }

    _json_collection = CollectionConfig(
        name="sa.profiles",
        unique_fields=["name"],
    )

    name = StringField(unique=True, required=True)
    description = StringField(required=False)
    # Global ID
    uuid = UUIDField(binary=True)

    _default_cache = cachetools.TTLCache(maxsize=100, ttl=60)

    def __str__(self) -> str:
        return self.name

    def to_json(self) -> str:
        return to_json(
            {
                "$collection": self._json_collection.name,
                "name": self.name,
                "uuid": self.uuid,
                "description": self.description,
            },
            order=["name", "uuid", "description"],
        )

    def get_json_path(self) -> Path:
        vendor, soft = self.name.split(".")
        return safe_json_path(vendor, soft)

    def get_profile(self):
        try:
            return loader.get_profile(self.name)()
        except TypeError as e:
            raise SANoProfileError from e

    @property
    def is_generic(self) -> bool:
        return self.name == GENERIC_PROFILE

    @classmethod
    def get_generic_profile_id(cls):
        if not hasattr(cls, "_generic_profile_id"):
            cls._generic_profile_id = Profile.objects.filter(name=GENERIC_PROFILE).first().id
        return cls._generic_profile_id

    @classmethod
    def iter_lazy_labels(cls, profile: Profile) -> Iterator[str]:
        yield f"noc::profile::{profile.name}::="

    @classmethod
    @cachetools.cached(_default_cache, lock=id_lock)
    def get_default_profile(cls) -> str:
        sap = Profile.objects.filter(name=GENERIC_PROFILE).first()
        if not sap:
            sap = Profile(
                name=GENERIC_PROFILE,
                uuid=uuid.UUID("50f75316-8a79-41f5-85ed-da313b9ca83b"),
            )
            sap.save()
        return str(sap.id)
