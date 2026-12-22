# ---------------------------------------------------------------------
# ReportParam
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    DictField,
    EmbeddedDocumentListField,
    ListField,
    StringField,
)

# NOC modules
from noc.models.partials.paramconditionvalue import ParamConditionValue


class ReportParam(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}
    name = StringField(required=True)
    description = StringField(required=False)
    label = StringField()
    type = StringField(
        choices=[
            "integer",
            "string",
            "date",
            "model",
            "model_multi",
            "choice",
            "combo-choice",
            "bool",
            "fields_selector",
        ],
        required=True,
    )
    model_id = StringField()
    choices = ListField(StringField())
    required = BooleanField(default=False)
    default = StringField(required=False)
    condition_param = StringField(required=False)
    condition_values = EmbeddedDocumentListField(ParamConditionValue, required=False)
    hide = BooleanField(default=False)
    localization = DictField()

    def __str__(self):
        return self.name

    @property
    def json_data(self) -> dict[str, Any]:
        r = {
            "name": self.name,
            "description": self.description,
            "label": self.label,
            "type": self.type,
            "hide": self.hide,
        }
        if self.model_id:
            r["model_id"] = self.model_id
        if self.choices:
            r["choices"] = self.choices
        if self.required:
            r["required"] = self.required
        if self.default:
            r["default"] = self.default
        if self.condition_param:
            r["condition_param"] = self.condition_param
        if self.condition_values:
            r["condition_values"] = [x.json_data for x in self.condition_values]
        return r
