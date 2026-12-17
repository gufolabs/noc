# ----------------------------------------------------------------------
# managedobjectselector set vc_domain
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Placeholder migration.

    Placeholder migration disabled because it conflicts with the later managed
    object selector migration.
    """

    aliases = ["sa.0072_managedobject_set_vcdomain"]

    def migrate(self) -> None:
        return  # Conflicts with 0087_managedobjectselector_managed, skip
