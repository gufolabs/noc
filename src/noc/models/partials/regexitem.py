# ----------------------------------------------------------------------
# RegexItem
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

# NOC modules
from noc.models.types.label_consts import REGEX_LABEL_SCOPES


class RegexItem(EmbeddedDocument):
    regexp = StringField(required=True)
    regexp_compiled = StringField(required=False)
    # Set Multiline flag
    flag_multiline = BooleanField(default=False)
    # Set DotAll flag
    flag_dotall = BooleanField(default=False)
    scope = StringField(choices=list(REGEX_LABEL_SCOPES), required=True)

    def __str__(self):
        return f"{self.scope}: {self.regexp}, {'MULTI' if self.flag_multiline else ''}|{'DOTALL' if self.flag_dotall else ''}"
