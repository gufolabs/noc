# ----------------------------------------------------------------------
# Param
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from jinja2 import Template as Jinja2Template
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField

from ..capability import Capability


class Param(EmbeddedDocument):
    name = StringField(required=True)
    ignore = BooleanField(default=False)  # Ignore field value
    required = BooleanField(default=False)
    hide = BooleanField(default=False)
    default_expression = StringField()
    param = StringField(required=False)
    set_capability: Capability | None = PlainReferenceField(Capability, required=False)
    preferred_template_value = BooleanField(default=False)  # Template value override user
    override_existing = BooleanField(default=False)  # Template value

    def __str__(self) -> str:
        return self.name

    @property
    def json_data(self) -> dict[str, Any]:
        r = {
            "name": self.name,
            # "preferred_template_value": self.preferred_template_value,
            "ignore": self.ignore,
            "required": self.required,
        }
        if self.param:
            r["param"] = self.param
        if self.set_capability:
            r["set_capability__uuid"] = self.set_capability.uuid
        if self.default_expression:
            r["default_expression"] = self.default_expression
        return r

    def render_default(self, **kwargs) -> str:
        return Jinja2Template(self.default_expression or "").render(kwargs)
