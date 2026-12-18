# ----------------------------------------------------------------------
# managedobjectprofile tags
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import TagsField


class Migration(BaseMigration):
    """Add the tags field to object profiles.

    Add the tags field to managed object profiles.
    """

    aliases = ["sa.0110_managedobjectprofile_tags"]

    def migrate(self) -> None:
        self.db.add_column("sa_managedobjectprofile", "tags", TagsField(null=True, blank=True))
