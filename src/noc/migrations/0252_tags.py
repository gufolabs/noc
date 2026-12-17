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
    """Add the tags field to object notification rules.

    Add the tags field to object notification rules.
    """

    aliases = ["cm.0015_tags"]
    TAG_MODELS = ["cm_objectnotify"]

    def migrate(self) -> None:
        for m in self.TAG_MODELS:
            self.db.add_column(m, "tags", AutoCompleteTagsField(null=True, blank=True))
