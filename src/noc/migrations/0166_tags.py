# ----------------------------------------------------------------------
# tags
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import AutoCompleteTagsField


class Migration(BaseMigration):
    """Add the tags field to KB entries and templates.

    Add the tags field to KB entries and KB entry templates.
    """

    aliases = ["kb.0006_tags"]
    TAG_MODELS = ["kb_kbentry", "kb_kbentrytemplate"]

    def migrate(self) -> None:
        for m in self.TAG_MODELS:
            self.db.add_column(m, "tags", AutoCompleteTagsField(null=True, blank=True))

    def backwards(self) -> None:
        for m in self.TAG_MODELS:
            self.db.delete_column(m, "tags")
