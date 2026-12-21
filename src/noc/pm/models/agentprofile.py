# ----------------------------------------------------------------------
# AgentProfile
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from functools import partial
from threading import Lock
from typing import Self, cast

# Third-party modules
import cachetools
from mongoengine.document import Document
from mongoengine.fields import BooleanField, IntField, StringField

# NOC modules
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import PlainReferenceField
from noc.wf.models.workflow import Workflow

id_lock = Lock()


@on_delete_check(check=[("pm.Agent", "profile")])
class AgentProfile(ModelIdMixin, DocumentByIdMixin, Document):
    meta = {"collection": "agentprofiles", "strict": False, "auto_create_index": False}
    _model_id = "pm.AgentProfile"

    name = StringField(unique=True, required=True)
    description = StringField()
    zk_check_interval = IntField(default=60)
    workflow: Workflow = PlainReferenceField(
        Workflow, default=partial(Workflow.get_default_workflow, "pm.AgentProfile")
    )
    update_addresses = BooleanField(default=True)

    _default_cache = cachetools.TTLCache(maxsize=100, ttl=60)

    DEFAULT_PROFILE_NAME = "default"
    DEFAULT_WORKFLOW_NAME = "Agent Default"

    def __str__(self):
        return self.name

    @classmethod
    @cachetools.cached(_default_cache, lock=id_lock)
    def get_default_profile(cls) -> Self:
        sp = AgentProfile.objects.filter(name=cls.DEFAULT_PROFILE_NAME).first()
        if not sp:
            sp = cls(
                name=cls.DEFAULT_PROFILE_NAME,
                workflow=Workflow.objects.filter(name=cls.DEFAULT_WORKFLOW_NAME).first(),
            )
            sp.save()
        return cast("Self", sp)
