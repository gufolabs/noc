# ---------------------------------------------------------------------
# Firmware
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
import threading
import uuid
from contextlib import suppress
from pathlib import Path

# Third-party modules
import cachetools
from mongoengine.document import Document
from mongoengine.errors import NotUniqueError
from mongoengine.fields import StringField, UUIDField

# NOC modules
from noc.core.change.decorator import change
from noc.core.collection.config import CollectionConfig
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.collection import CollectionMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import PlainReferenceField
from noc.core.path import safe_json_path
from noc.core.prettyjson import to_json

from .profile import Profile
from .vendor import Vendor

id_lock = threading.Lock()


@change
@on_delete_check(
    check=[
        ("sa.ManagedObject", "version"),
        ("sa.ManagedObject", "next_version"),
        ("inv.FirmwarePolicy", "firmware"),
    ]
)
class Firmware(ModelIdMixin, DocumentByIdMixin, DocumentBiSyncMixin, CollectionMixin, Document):
    meta = {
        "collection": "firmwares",
        "strict": False,
        "auto_create_index": False,
        "indexes": [{"fields": ["profile", "vendor", "version"], "unique": True}],
    }
    _model_id = "inv.Firmware"

    _json_collection = CollectionConfig(
        name="inv.firmwares",
        depends_on=["sa.profiles"],
        unique_fields=["profile", "vendor", "version"],
    )

    # Global ID
    uuid = UUIDField(binary=True)
    profile: Profile = PlainReferenceField(Profile, required=True)
    vendor: Vendor = PlainReferenceField(Vendor, required=True)
    version = StringField()
    description = StringField()
    download_url = StringField()
    # Full name, combined from profile and version
    full_name = StringField()

    _ensure_cache = cachetools.TTLCache(1000, ttl=60)
    _object_settings_cache = cachetools.TTLCache(100, ttl=600)

    def __str__(self) -> str:
        return str(self.full_name or self.version)

    def __eq__(self, other: object) -> bool:
        if not other:
            return False
        if isinstance(other, Firmware):
            if self.profile != other.profile:
                # Not comparable
                return False
            other = other.version
        r = self.get_profile().cmp_version(self.version, other)
        if r is None:
            return False
        return r == 0

    def __lt__(self, other: Firmware) -> bool:
        if not other:
            return False
        if isinstance(other, Firmware):
            if self.profile != other.profile:
                # Not comparable
                return False
            other = other.version

        r = self.get_profile().cmp_version(self.version, other)
        if r is None:
            return False
        return r < 0

    def __le__(self, other: Firmware) -> bool:
        if not other:
            return False
        if isinstance(other, Firmware):
            if self.profile != other.profile:
                # Not comparable
                return False
            other = other.version
        r = self.get_profile().cmp_version(self.version, other)
        if r is None:
            return False
        return r <= 0

    def __hash__(self) -> int:
        return hash(f"{self.profile.id}{self.vendor.id}{self.version}")

    def clean(self) -> None:
        self.full_name = f"{self.profile.name} {self.version}"
        super().clean()

    def to_json(self) -> str:
        return to_json(
            {
                "$collection": self._json_collection.name,
                "profile__name": self.profile.name,
                "vendor__code": self.vendor.code[0],
                "version": self.version,
                "uuid": self.uuid,
            },
            order=["profile__name", "vendor__code", "version", "uuid"],
        )

    def get_json_path(self) -> Path:
        return safe_json_path(self.vendor.code[0], self.profile.name or "", self.version or "")

    @classmethod
    @cachetools.cached(_ensure_cache, key=lambda s, p, v, vv: f"{p.id}-{v.id}-{vv}", lock=id_lock)
    def ensure_firmware(cls, profile, vendor, version) -> Firmware | None:
        """
        Get or create firmware by profile, vendor and version
        """
        while True:
            firmware = Firmware.objects.filter(
                profile=profile.id, vendor=vendor.id, version=version
            ).first()
            if firmware:
                return firmware
            with suppress(NotUniqueError):
                # Already created by concurrent process, reread
                firmware = Firmware(
                    profile=profile, vendor=vendor, version=version, uuid=uuid.uuid4()
                )
                firmware.save()
                return firmware

    def get_profile(self):
        """
        Getting profile methods
        Exa:
         fw.get_profile().cmp_version(i)
        """
        profile = getattr(self, "_profile", None)
        if not profile:
            self._profile = self.profile.get_profile()
        return self._profile

    @cachetools.cached(_object_settings_cache, key=lambda x: str(x.id))
    def get_effective_object_settings(self) -> dict[str, str | int]:
        from .firmwarepolicy import FirmwarePolicy

        r = {}
        for fwp in FirmwarePolicy.get_effective_policies(self):
            if fwp.object_settings:
                r.update(fwp.object_settings)
        return r
