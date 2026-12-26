# ----------------------------------------------------------------------
# Subscriber Profile
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from typing import ClassVar

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import BooleanField, IntField, ListField, StringField

# NOC modules
from noc.core.change.decorator import change
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin

# NOC models
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField

from .remotesystem import RemoteSystem
from .style import Style
from .workflow import Workflow


@change
@on_delete_check(check=[("crm.Subscriber", "profile")])
class SubscriberProfile(ModelIdMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document, LabelMixin):
    meta = {"collection": "subscriberprofiles", "strict": False, "auto_create_index": False}
    _model_id = "crm.SubscriberProfile"
    enable_setting: ClassVar[str | None] = "enable_subscriber"

    name = StringField(unique=True, required=True)
    description = StringField()
    style: Style | None = ForeignKeyField(Style, required=False)
    workflow: Workflow = PlainReferenceField(Workflow, required=True)
    # FontAwesome glyph
    glyph = StringField()
    # Glyph order in summary
    display_order = IntField(default=100)
    # Show in total summary
    show_in_summary = BooleanField(default=True)
    # Labels
    labels = ListField(StringField())
    effective_labels = ListField(StringField())
    # Alarm weight
    weight = IntField(default=0)
    # Integration with external NRI and TT systems
    # Reference to remote system object has been imported from
    remote_system: RemoteSystem | None = PlainReferenceField(RemoteSystem)
    # Object id in remote system
    remote_id = StringField()

    def __str__(self) -> str:
        return self.name

    def get_css_class(self) -> str | None:
        return self.style.get_css_class() if self.style else None
