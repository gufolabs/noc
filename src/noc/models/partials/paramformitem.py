# ----------------------------------------------------------------------
# ParamFormItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    StringField,
)


class ParamFormItem(EmbeddedDocument):
    # Validate
    name = StringField(required=True)
    hint = StringField()  # Comment for user
    label = StringField()  # Field name
    # is_required = BooleanField(default=False)
    type = StringField(choices=[("integer", "Integer"), ("string", "String")], default="string")
    model_id = StringField()
    validation_method = StringField(choices=["regex", "eq", "choices"])
    validation_expression = StringField()
    validation_range = StringField()

    def __str__(self) -> str:
        return self.name

    @property
    def json_data(self) -> dict[str, Any]:
        r = {
            "name": self.name,
            "type": self.type,
        }
        if self.label:
            r["hint"] = self.label
        if self.hint:
            r["hint"] = self.hint
        if self.validation_method:
            r["validation_method"] = self.validation_method
            r["validation_expression"] = self.validation_expression
        return r
