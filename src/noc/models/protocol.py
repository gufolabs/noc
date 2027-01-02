# ----------------------------------------------------------------------
# Protocol
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports

# Python modules
from collections.abc import Iterable
from typing import Any

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import (
    EmbeddedDocumentListField,
    ListField,
    ReferenceField,
    StringField,
    UUIDField,
)
from mongoengine.queryset.base import NULLIFY

# NOC modules
from noc.core.collection.config import CollectionConfig
from noc.core.discriminator import (
    scopes,
)
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_code.document import DocumentByCodeMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.collection import CollectionMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin

# from mongoengine.errors import ValidationError
from noc.core.mongo.fields import PlainReferenceField
from noc.core.prettyjson import to_json
from noc.core.protodcsources.base import BaseDiscriminatorSource

from .partials.discriminatorattr import DiscriminatorAttr  # noqa: F401
from .partials.protocolattr import ProtocolAttr  # noqa: F401
from .technology import Technology
from .types.protocol_consts import (
    PROTOCOL_DIRECTION_CODES,  # noqa: F401
    rx_mode,  # noqa: F401
)
from .types.protocolvariant import ProtocolVariant  # noqa: F401


@on_delete_check(check=[("inv.ObjectModel", "connections__protocols__protocol")])
class Protocol(
    ModelIdMixin,
    DocumentByCodeMixin,
    DocumentByIdMixin,
    DocumentBiSyncMixin,
    CollectionMixin,
    Document,
):
    """
    Technology

    Abstraction to restrict ResourceGroup links
    """

    meta = {
        "collection": "protocols",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["code"],
    }
    _model_id = "inv.Protocol"

    _json_collection = CollectionConfig(
        name="inv.protocols",
        unique_fields=["code", "uuid"],
    )

    name = StringField()
    code = StringField(unique=True, required=True)
    description = StringField()
    uuid = UUIDField(binary=True)
    technology: Technology = PlainReferenceField(Technology)
    data = EmbeddedDocumentListField(ProtocolAttr)
    connection_schema = StringField(
        choices=[
            ("U", "Unidirectional"),
            ("BO", "Bidirectional over One Connection"),
            ("BD", "Bidirectional over Differ Connection"),
        ],
        default="BD",
    )
    # Discriminators
    discriminator: str = StringField(
        choices=[*list(scopes), "loader"],
        required=False,
    )
    discriminator_loader = StringField(default=None)
    discriminator_default = StringField(default=None)  # Alias table ?
    transport_protocols = ListField(ReferenceField("self", reverse_delete_rule=NULLIFY))
    # For
    # use_helper
    # helper = StringField()

    def __str__(self) -> str:
        return self.code

    @classmethod
    def _reset_caches(cls, id) -> None:
        cls.invalidate_id_cache(id)

    def get_data(self, interface: str, key: str, **kwargs) -> Any:
        for item in self.data:
            if item.interface == interface and item.attr == key:
                return item.value
        return None

    @property
    def json_data(self) -> dict[str, Any]:
        r = {
            "name": self.name,
            "code": self.code,
            "$collection": self._json_collection.name,
            "uuid": self.uuid,
            "description": self.description,
            "technology__name": self.technology.name,
            "connection_schema": self.connection_schema,
            "data": [c.json_data for c in self.data],
        }
        if self.discriminator:
            r["discriminator"] = self.discriminator
        if self.discriminator_loader:
            r["discriminator_loader"] = self.discriminator_loader
        if self.discriminator_default:
            r["discriminator_default"] = self.discriminator_default
        return r

    def to_json(self) -> str:
        return to_json(
            self.json_data,
            order=["name", "code", "$collection", "uuid", "description", "technology", "data"],
        )

    @classmethod
    def get_variant_by_code(cls, code: str) -> ProtocolVariant:
        """
        Return protocol variant by code
        Args:
            code: Protocol Variant code
        """
        return ProtocolVariant.get_by_code(code)

    @property
    def allow_different_connection(self) -> bool:
        return self.connection_schema != "BO"

    def iter_protocol_variants(self) -> Iterable[ProtocolVariant]:
        """
        @todo combinations
        """
        yield ProtocolVariant(self)
        if self.allow_different_connection != "BO":
            yield ProtocolVariant(self, ">")
            yield ProtocolVariant(self, "<")
        if self.discriminator != "D":
            return
        ds = self.get_discriminator_source()
        for code in ds:
            yield ProtocolVariant(self, "<", code)
            yield ProtocolVariant(self, ">", code)

    def get_discriminator_source(
        self, data: list[ProtocolAttr] | None = None
    ) -> BaseDiscriminatorSource | None:
        # NOC modules
        from noc.core.protodcsources.base import discriminator_source_loader

        ds = discriminator_source_loader.get(str(self.discriminator_loader or ""))
        if not ds:
            msg = f"Unknown DiscriminatorLoader: {self.discriminator_loader}"
            raise ValueError(msg)
        return ds(self, data)  # ty: ignore[invalid-argument-type]
