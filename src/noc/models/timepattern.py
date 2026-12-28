# ---------------------------------------------------------------------
# TimePattern database model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from threading import Lock

# Third-party modules
import cachetools
from django.db import models

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.timepattern import TimePattern as TP

id_lock = Lock()


@on_delete_check(
    check=[
        # ("fm.EscalationItem", "administrative_domain")
        ("aaa.UserContact", "time_pattern"),
        ("fm.AlarmTrigger", "time_pattern"),
        ("fm.EventTrigger", "time_pattern"),
        ("main.TimePatternTerm", "time_pattern"),
        ("main.NotificationGroupUserSettings", "time_pattern"),
        ("maintenance.Maintenance", "time_pattern"),
        ("sa.ManagedObject", "time_pattern"),
    ]
)
class TimePattern(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    Time Patterns

    Attributes:
        name: Name
        description: Description
    """

    class Meta:
        db_table = "timepattern"
        app_label = "main"

    _model_id = "main.TimePattern"

    name = models.CharField(max_length=64, unique=True)
    description = models.TextField(null=True, blank=True)

    _code_cache = cachetools.TTLCache(1000, ttl=60)

    def __str__(self) -> str:
        return self.name

    @classmethod
    @cachetools.cached(_code_cache, lock=id_lock)
    def get_code(cls, id):
        p = TimePattern.get_by_id(id)
        if p:
            return TP.compile_to_python([t.term for t in p.timepatternterm_set.all()])
        return None

    @property
    def time_pattern(self) -> TP:
        """
        Returns associated Time Pattern object
        """
        return TP([t.term for t in self.timepatternterm_set.all()])

    def match(self, d):
        """
        Matches DateTime objects against time pattern
        """
        return self.time_pattern.match(d)


# Avoid circular references
# No delete, fixed 'TimePattern' object has no attribute 'timepatternterm_set'
from .timepatternterm import TimePatternTerm  # noqa: F401
