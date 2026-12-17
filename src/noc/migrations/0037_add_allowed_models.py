# ----------------------------------------------------------------------
# Add Allowed Models to workflow
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Placeholder migration.

    Placeholder migration; the actual allowed_models update was moved to the
    next migration to fix a typo.
    """

    aliases = ["wf.0008_add_allowed_models"]

    def migrate(self) -> None:
        # Moved to 0009 for fixed bad typo
        pass
