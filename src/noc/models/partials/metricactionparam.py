# ---------------------------------------------------------------------
# MetricActionParam
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    FloatField,
    StringField,
)

from ..types.confdbquery_consts import TYPE_MAP


class MetricActionParam(EmbeddedDocument):
    meta = {"strict": False}
    name = StringField()
    type = StringField(choices=["str", "int", "bool", "float"], default="int")
    min_value = FloatField()
    max_value = FloatField()
    default = StringField()
    description = StringField()

    def __str__(self) -> str:
        return f"{self.name} ({self.type})"

    @property
    def json_data(self) -> dict[str, str | float | None]:
        return {
            "name": self.name,
            "type": self.type,
            "description": self.description,
            "min_value": self.min_value,
            "max_value": self.max_value,
            "default": self.default,
        }

    def clean_value(self, value):
        validator = TYPE_MAP[self.type]
        if hasattr(validator, "min_value") and self.min_value:
            validator.min_value = self.min_value
        if hasattr(validator, "max_value") and self.max_value:
            validator.max_value = self.max_value
        return validator.clean(value)
