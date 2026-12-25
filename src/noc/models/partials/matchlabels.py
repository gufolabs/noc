# ----------------------------------------------------------------------
# MatchLabels
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import ListField, StringField

from ..label import Label


class MatchLabels(EmbeddedDocument):
    labels = ListField(StringField())

    def __str__(self) -> str:
        return ", ".join(self.labels)

    def get_labels(self):
        return list(Label.objects.filter(name__in=self.labels))
