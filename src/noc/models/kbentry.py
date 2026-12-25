# ---------------------------------------------------------------------
# KBEntry model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import datetime as dt
import difflib
from typing import ClassVar

# Third-party modules
from django.contrib.postgres.fields import ArrayField
from django.db import models

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.services.web.apps.kb.parsers.base import kb_parser_loader

from .language import Language


@on_delete_check(
    delete=[
        ("kb.KBUserBookmark", "kb_entry"),
        ("kb.KBEntryHistory", "kb_entry"),
        ("kb.KBEntryPreviewLog", "kb_entry"),
        ("kb.KBGlobalBookmark", "kb_entry"),
        ("kb.KBEntryAttachment", "kb_entry"),
    ]
)
class KBEntry(ModelIdMixin, ModelByIdMixin, NOCModel, LabelMixin):
    """
    KB Entry

    Attributes:
        subject: Subject
        body: Body
        markup_language: Markup Language
        language: Language
    """

    class Meta:
        app_label = "kb"
        db_table = "kbentry"
        ordering = ("id",)

    _model_id = "kb.KBEntry"
    enable_setting: ClassVar[str | None] = "enable_kbentry"

    subject = models.CharField(max_length=256)
    body = models.TextField()
    language: Language = models.ForeignKey(
        Language,
        limit_choices_to={"is_active": True},
        on_delete=models.CASCADE,
    )
    markup_language = models.CharField(max_length=16, choices=[(x, x) for x in kb_parser_loader])
    labels = ArrayField(models.CharField(max_length=250), blank=True, null=True, default=list)
    effective_labels = ArrayField(
        models.CharField(max_length=250), blank=True, null=True, default=list
    )

    def __str__(self) -> str:
        if self.id:
            return f"KB{int(self.id)}: {self.subject}"
        return f"New: {self.subject}"

    def save(self, *args, **kwargs) -> None:
        """
        save model, compute body's diff and save event history
        """
        # NOC modules
        from noc.core.middleware.tls import get_user

        from .kbentryhistory import KBEntryHistory

        user = get_user()
        if self.id:
            old_body = KBEntry.objects.get(id=self.id).body
        else:
            old_body = ""
        super().save(*args, **kwargs)
        if old_body != self.body:
            diff = "\n".join(difflib.unified_diff(self.body.splitlines(), old_body.splitlines()))
            KBEntryHistory(
                kb_entry=self,
                user=user,
                diff=diff,
                timestamp=dt.datetime.now().replace(microsecond=0),
            ).save()

    @property
    def parser(self):
        """
        Wiki parser class
        """
        return kb_parser_loader.get(self.markup_language)

    @property
    def html(self):
        """
        Returns parsed HTML
        """
        return self.parser.to_html(self)

    @property
    def last_history(self):
        """
        Returns latest KBEntryHistory record
        """
        from .kbentryhistory import KBEntryHistory

        d = KBEntryHistory.objects.filter(kb_entry=self).order_by("-timestamp")[:1]
        if d:
            return d[0]
        return None

    @classmethod
    def last_modified(cls, num: int = 20):
        """
        Returns a list of last modified KB Entries
        """
        # Third-party modules
        from django.db import connection

        c = connection.cursor()
        c.execute(
            f"""
            SELECT kb_entry_id,MAX(timestamp)
            FROM kbentryhistory
            GROUP BY 1
            ORDER BY 2 DESC
            LIMIT {int(num)}"""
        )
        return [KBEntry.objects.get(id=r[0]) for r in c.fetchall()]

    def log_preview(self, user) -> None:
        """
        Write article preview log
        """
        from .kbentrypreviewlog import KBEntryPreviewLog

        KBEntryPreviewLog(kb_entry=self, user=user).save()

    @property
    def preview_count(self):
        """
        Returns preview count
        """
        return self.kbentrypreviewlog_set.count()

    @classmethod
    def most_popular(cls, num: int = 20):
        """
        Returns most popular articles
        """
        # Third-party modules
        from django.db import connection

        c = connection.cursor()
        c.execute(
            f"""
            SELECT kb_entry_id,COUNT(*)
            FROM kbentrypreviewlog
            GROUP BY 1
            ORDER BY 2 DESC
            LIMIT {int(num)}"""
        )
        return [KBEntry.objects.get(id=r[0]) for r in c.fetchall()]

    @classmethod
    def upload_to(cls, instance, filename) -> str:
        """
        Callable for KBEntryAttachment.file.upload_to
        """
        return f"kb/{int(instance.kb_entry.id)}/{filename}"

    @property
    def visible_attachments(self):
        """
        Returns a list of visible attachments
        """
        return [
            {"name": x.name, "size": x.size, "mtime": x.mtime, "description": x.description}
            for x in self.kbentryattachment_set.filter(is_hidden=False).order_by("name")
        ]

    @property
    def has_visible_attachments(self):
        return self.kbentryattachment_set.filter(is_hidden=False).exists()


# No delete, fixed 'KBEntry' object has no attribute 'kbentryattachment_set'
from .kbentryattachment import KBEntryAttachment  # noqa: F401
