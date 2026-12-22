# ---------------------------------------------------------------------
# InputMapping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    StringField,
)


class InputMapping(EmbeddedDocument):
    """
    Input parameter mapping.

    Arguments:
        name: Input parameter name, as passed to the action.
        value: Parameter value. Contains jinja2 template
            which will be rendered at actual code,
            using pipeline environment as context.
        job: If not empty, expose `result` variable
            containing job result.
    """

    name = StringField(required=True)
    value = StringField(required=True)
    job = StringField(required=False)

    def __str__(self) -> str:
        """Convert to string representation."""
        return f"{self.name} = {self.value}"
