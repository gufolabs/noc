# ----------------------------------------------------------------------
# ConvertFrom
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.errors import ValidationError
from mongoengine.fields import StringField

# NOC modules
from noc.core.expr import get_fn
from noc.core.mongo.fields import PlainReferenceField


class ConvertFrom(EmbeddedDocument):
    # Unit code
    unit = PlainReferenceField("pm.MeasurementUnits")
    # Expression to convert from other unit
    expr = StringField()

    def __str__(self) -> str:
        return self.unit

    def clean(self) -> None:
        try:
            get_fn(self.expr)
        except SyntaxError as e:
            msg = "Expression syntax error"
            raise ValidationError(msg) from e

    @property
    def json_data(self) -> dict[str, Any]:
        return {
            "unit__code": self.unit.code,
            "expr": self.expr,
        }
