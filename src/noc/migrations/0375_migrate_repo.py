# ---------------------------------------------------------------------
# Migrate mercurial repo to GridVCS
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import os
import subprocess
import sys
from pathlib import Path

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["sa.0076_migrate_repo"]
    SCRIPT = "scripts/migrate-repo"

    def migrate(self) -> None:
        if Path(self.SCRIPT).is_file() and os.access(self.SCRIPT, os.X_OK):
            subprocess.check_call([sys.executable, self.SCRIPT, "config"])
