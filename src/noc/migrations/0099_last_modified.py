# ----------------------------------------------------------------------
# last modified
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt
from pathlib import Path

# Third-party modules
from django.db import models

# NOC modules
from noc.config import config
from noc.core.migration.base import BaseMigration

TYPES = {"config": "config", "prefixlist": "prefix-list", "dns": "dns", "rpsl": "rpsl"}


class Migration(BaseMigration):
    """Add the last_modified column to configuration objects.

    Add the last_modified column to all configuration object tables and fill it
    from the modification time of the repository files when available.
    """

    aliases = ["cm.0007_last_modified"]

    def migrate(self) -> None:
        repo_root = config.path.repo
        for ot in TYPES:
            self.db.add_column(
                f"cm_{ot}",
                "last_modified",
                models.DateTimeField(blank=True, null=True),
            )
            if repo_root:
                repo = Path(repo_root) / TYPES[ot]
                for id, repo_path in self.db.execute(f"SELECT id,repo_path FROM cm_{ot}"):
                    path = repo / repo_path
                    if path.exists():
                        lm = dt.datetime.fromtimestamp(path.stat().st_mtime)
                        self.db.execute(
                            f"UPDATE cm_{ot} SET last_modified=%s WHERE id=%s", [lm, id]
                        )
