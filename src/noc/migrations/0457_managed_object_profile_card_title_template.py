# ----------------------------------------------------------------------
# managedobjectprofile card title template
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["sa.0115_managed_object_profile_card_title_template"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "card_title_template",
            models.CharField(
                max_length=256,
                default="{{ object.object_profile.name }}: {{ object.name }}",
            ),
        )
