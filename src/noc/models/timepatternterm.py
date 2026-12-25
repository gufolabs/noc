# ---------------------------------------------------------------------
# TimePatternTerm database model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from collections.abc import Iterator

# Third-party modules
from django.db import models

# NOC modules
from noc.core.change.decorator import change
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_init
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.timepattern import TimePattern as TP

from .timepattern import TimePattern


@on_init
@change
class TimePatternTerm(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    Time pattern terms

    Attributes:
        term: Term
        time_pattern: Time Pattern
    """

    class Meta:
        db_table = "timepatternterm"
        app_label = "main"
        unique_together = [("time_pattern", "term")]

    _model_id = "main.TimePatternTerm"

    time_pattern: TimePattern = models.ForeignKey(TimePattern, on_delete=models.CASCADE)
    term = models.CharField(max_length=256)

    def __str__(self) -> str:
        return f"{self.time_pattern.name}: {self.term}"

    @classmethod
    def check_syntax(cls, term) -> None:
        """
        Checks Time Pattern syntax. Raises SyntaxError in case of error
        """
        TP(term)

    def save(self, *args, **kwargs) -> None:
        """
        Check syntax before save
        """
        TimePatternTerm.check_syntax(self.term)
        super().save(*args, **kwargs)

    def iter_changed_datastream(self, changed_fields=None) -> Iterator[tuple[str, int | str]]:
        from .managedobject import ManagedObject

        for mo in ManagedObject.objects.filter(time_pattern=self.time_pattern):
            yield from mo.iter_changed_datastream(changed_fields=changed_fields)
