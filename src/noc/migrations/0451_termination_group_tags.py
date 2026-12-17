# ----------------------------------------------------------------------
# terminationgroup tags
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import TagsField


class Migration(BaseMigration):
    """Add the tags field to termination groups.

    Add the tags field to termination groups.
    """

    aliases = ["sa.0109_termination_group_tags"]

    def migrate(self) -> None:
        self.db.add_column("sa_terminationgroup", "tags", TagsField(null=True, blank=True))
