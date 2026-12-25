# ----------------------------------------------------------------------
# ActionCommandsTestCase
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    DictField,
    StringField,
)


class ActionCommandsTestCase(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    output = StringField()
    context = DictField()

    @property
    def json_data(self) -> dict[str, str | dict[str, str] | None]:
        return {
            "output": self.output,
            "context": self.context,
        }
