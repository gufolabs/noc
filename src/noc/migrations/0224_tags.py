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
    """Add tags to activators and managed objects.

    Add the tags field to activators and managed objects and the filter_tags
    field to managed object selectors.
    """

    aliases = ["sa.0025_tags"]
    TAG_MODELS = ["sa_activator", "sa_managedobject"]

    def migrate(self) -> None:
        for m in self.TAG_MODELS:
            self.db.add_column(m, "tags", AutoCompleteTagsField(null=True, blank=True))
        self.db.add_column(
            "sa_managedobjectselector",
            "filter_tags",
            AutoCompleteTagsField(null=True, blank=True),
        )
