# ---------------------------------------------------------------------
# pyRule model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import datetime as dt

# Third-party modules
from mongoengine.document import Document
from mongoengine.errors import ValidationError
from mongoengine.fields import DateTimeField, StringField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin


class PyRule(ModelIdMixin, Document):
    meta = {"collection": "pyrules", "strict": False, "auto_create_index": False}
    _model_id = "main.PyRule"
    # Relative modules name
    # i.e. test.mod1 for noc.pyrules.test.mod1
    name = StringField(unique=True, regex=r"^([a-zA-Z_][a-zA-Z0-9_]*)(\.[a-zA-Z_][a-zA-Z0-9_]*)*$")
    description = StringField()
    # Source code
    source = StringField()
    last_changed = DateTimeField()

    def __str__(self) -> str:
        return str(self.name)

    @property
    def full_name(self) -> str:
        return f"noc.pyrules.{self.name}"

    def clean(self) -> None:
        # Check source code
        try:
            compile(str(self.source), "<string>", "exec")
        except SyntaxError as e:
            msg = f"Cannot compile pyRule: {e}"
            raise ValidationError(msg) from e
        # Update last_changed
        self.last_changed = dt.datetime.now()
