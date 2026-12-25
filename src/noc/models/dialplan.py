# ---------------------------------------------------------------------
# DialPlan model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import StringField

# NOC modules
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin


@on_delete_check(check=[("phone.PhoneRange", "dialplan"), ("phone.PhoneNumber", "dialplan")])
class DialPlan(ModelIdMixin, DocumentByIdMixin, Document):
    meta = {"collection": "dialplans", "strict": False, "auto_create_index": False}
    _model_id = "phone.DialPlan"

    name = StringField(unique=True, required=True)
    description = StringField()
    # Phone mask (regular expression)
    mask = StringField()

    def __str__(self) -> str:
        return self.name

    def get_category(self, number):
        """
        Returns number category for a number
        """
        from .numbercategory import NumberCategory

        for dialplan, rx, category in NumberCategory.get_rules():
            if dialplan != self:
                continue
            if rx.search(number):
                return category
        return None
