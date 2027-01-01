# ---------------------------------------------------------------------
# ModelInterfaceAttr
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import BooleanField, StringField

# NOC modules
from noc.core.validators import is_objectid

from ..types.modelinterface_consts import A_TYPE


class ModelInterfaceAttr(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}
    name = StringField()
    type = StringField(choices=[(t, t) for t in A_TYPE])  # ty: ignore[invalid-argument-type]
    description = StringField()
    required = BooleanField(default=False)
    is_const = BooleanField(default=False)
    # default
    # ref

    def __str__(self) -> str:
        return str(self.name)

    def __eq__(self, v):
        return (
            self.name == v.name
            and self.type == v.type
            and self.description == v.description
            and self.required == v.required
            and self.is_const == v.is_const
        )

    def _clean(self, value):
        return getattr(self, f"clean_{self.type}")(value)

    def clean_str(self, value):
        return value

    def clean_int(self, value) -> int:
        return int(value)

    def clean_float(self, value) -> float:
        if isinstance(value, str):
            return float(value.replace(",", "."))
        return float(value)

    def clean_bool(self, value) -> bool:
        value = value.lower()
        if value in ("yes", "y", "t", "true"):
            return True
        try:
            v = int(value)
            return v != 0
        except ValueError:
            return False

    def clean_objectid(self, value):
        value = value.lower()
        if is_objectid(value):
            return value
        msg = f"Value {value} is not ObjectID"
        raise ValueError(msg)

    def clean_strlist(self, value):
        if isinstance(value, str):
            return value.split(",")
        return value
