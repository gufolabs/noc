# ---------------------------------------------------------------------
# ObjectModelConnection
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.errors import ValidationError
from mongoengine.fields import (
    EmbeddedDocumentListField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField

from ..connectiontype import ConnectionType
from ..types.objectmodel_consts import rx_composite_pins_validate
from .objectmodel_modelattr import ModelAttr
from .protocolvariantitem import ProtocolVariantItem


class ObjectModelConnection(EmbeddedDocument):
    _meta = {"strict": False, "auto_create_index": False}

    name = StringField(required=True)
    description = StringField()
    type = PlainReferenceField(ConnectionType)
    direction = StringField(choices=["i", "o", "s"])  # Inner slot  # Outer slot  # Connection
    gender = StringField(choices=["s", "m", "f"])
    combo = StringField(required=False)
    group = StringField(required=False)
    cross_direction: str | None = StringField(
        choices=["i", "o", "s"], required=False
    )  # Inner  # Outer  # Any
    protocols = EmbeddedDocumentListField(ProtocolVariantItem)
    cfg_context: str = StringField()
    internal_name = StringField(required=False)
    composite = StringField(required=False)
    composite_pins = StringField(required=False)
    data = EmbeddedDocumentListField(ModelAttr)

    def __str__(self) -> str:
        return str(self.name)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, ObjectModelConnection):
            return NotImplemented
        return (
            self.name == other.name
            and self.description == other.description
            and self.type.id == other.type.id
            and self.direction == other.direction
            and self.gender == other.gender
            and self.combo == other.combo
            and self.cfg_context == other.cfg_context
            and self.group == other.group
            and self.cross_direction == other.cross_direction
            and self.protocols == other.protocols
            and self.internal_name == other.internal_name
            and self.composite == other.composite
            and self.composite_pins == other.composite_pins
            and self.data != other.data
        )

    @property
    def json_data(self) -> dict[str, Any]:
        r = {
            "name": self.name,
            "description": self.description,
            "type__name": self.type.name,
            "direction": self.direction,
            "gender": self.gender,
        }
        if self.combo:
            r["combo"] = self.combo
        if self.protocols:
            r["protocols"] = [pv.json_data for pv in self.protocols]
        if self.internal_name:
            r["internal_name"] = self.internal_name
        if self.composite:
            r["composite"] = self.composite
        if self.composite_pins:
            r["composite_pins"] = self.composite_pins
        if self.cross_direction:
            r["cross_direction"] = self.cross_direction
        if self.group:
            r["group"] = self.group
        if self.data:
            r["data"] = [d.json_data for d in self.data]
        return r

    def clean(self) -> None:
        if self.type.name in {"Composed", "Combined"} and (
            self.direction != "s" or self.gender != "s"
        ):
            msg = 'Direction and gender fields on Composed or Combined connection type must be "s"'
            raise ValidationError(msg)
        if self.composite_pins and not rx_composite_pins_validate.match(self.composite_pins):
            msg = "Composite pins not match format: N-N"
            raise ValidationError(msg)
        super().clean()

    def get_protocols(self, context: str) -> list[ProtocolVariantItem]:
        r = []
        for p in self.protocols:
            if context and p.cfg_context != context:
                continue
            r.append(p)
        return r

    @property
    def is_inner(self) -> bool:
        """
        Check if connection is inner.
        """
        return self.direction == "i"

    @property
    def is_outer(self) -> bool:
        """
        Check if connection is outer.
        """
        return self.direction == "o"

    @property
    def is_same_level(self) -> bool:
        """
        Check if connection is on same level.
        """
        return self.direction == "s"
