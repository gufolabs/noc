# ----------------------------------------------------------------------
# MatchRule
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.errors import ValidationError
from mongoengine.fields import (
    IntField,
    ListField,
    StringField,
)

# NOC modules
from noc.core.text import ranges_to_list


class MatchRule(EmbeddedDocument):
    dynamic_order = IntField(default=0)
    labels = ListField(StringField())
    include_expression = StringField()

    def get_match_expr(self) -> dict[str, Any]:
        r = {}
        if self.labels:
            r["labels"] = {"$all": list(self.labels)}
        if self.include_expression:
            r["asn"] = {"$any": ranges_to_list(self.include_expression)}
        return r

    def clean(self) -> None:
        if self.include_expression:
            try:
                ranges_to_list(self.include_expression)
            except (SyntaxError, ValueError) as e:
                raise ValidationError(
                    field_name="asn_ranges", message="Syntax Error on ASN Ranges"
                ) from e
        super().clean()
