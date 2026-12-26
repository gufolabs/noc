# ----------------------------------------------------------------------
# Subscriber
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
from mongoengine.fields import ListField, StringField

# NOC modules
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField
from noc.core.wf.decorator import workflow

from .project import Project
from .remotesystem import RemoteSystem
from .state import State
from .subscriberprofile import SubscriberProfile


@on_delete_check(check=[("inv.Channel", "subscriber"), ("sa.Service", "subscriber")])
@workflow
class Subscriber(ModelIdMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document, LabelMixin):
    meta = {
        "collection": "subscribers",
        "indexes": ["name", "labels", "effective_labels"],
        "strict": False,
        "auto_create_index": False,
    }
    _model_id = "crm.Subscriber"
    enable_setting: ClassVar[str | None] = "enable_subscriber"

    name = StringField()
    description = StringField()
    profile: SubscriberProfile = PlainReferenceField(SubscriberProfile, required=True)
    state: State | None = PlainReferenceField(State)
    # Main address
    address = StringField()
    # Technical contacts
    tech_contact_person = StringField()
    tech_contact_phone = StringField()
    project: Project | None = ForeignKeyField(Project)
    # Labels
    labels = ListField(StringField())
    effective_labels = ListField(StringField())
    # Integration with external NRI and TT systems
    # Reference to remote system object has been imported from
    remote_system: RemoteSystem | None = PlainReferenceField(RemoteSystem)
    # Object id in remote system
    remote_id = StringField()

    def __str__(self) -> str:
        return str(self.name)

    def get_css_class(self) -> str | None:
        return self.profile.get_css_class() if self.profile else None
