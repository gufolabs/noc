# ----------------------------------------------------------------------
# ConstraintItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    StringField,
)


class ConstraintItem(EmbeddedDocument):
    """
    Constraint Item.

    Attributes:
        type: Constraint type, include of exclude.
        strict: Generate fault if constraint cannot be met.
        resource: Resource reference.
    """

    type = StringField(choices=["i", "e"])
    strict = BooleanField()
    resource = StringField()
