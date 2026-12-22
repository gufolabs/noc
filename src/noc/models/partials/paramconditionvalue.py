# ---------------------------------------------------------------------
# ParamConditionValue
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    StringField,
)


class ParamConditionValue(EmbeddedDocument):
    value = StringField(required=True)
    # default value for related component
    default_value = StringField(required=True)

    @property
    def json_data(self) -> dict[str, Any]:
        return {
            "value": self.value,
            "default_value": self.default_value,
        }
