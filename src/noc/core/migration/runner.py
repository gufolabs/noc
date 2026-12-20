# ----------------------------------------------------------------------
# Migration Runner
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt
import logging
from collections.abc import Iterator
from pathlib import Path

# NOC modules
from noc.config import config
from noc.core.mongo.connection import get_db

from .base import BaseMigration, migration_loader


class MigrationRunner:
    def __init__(self) -> None:
        self.db = get_db()
        self.hist_coll = self.db["migrations"]
        self.logger = logging.getLogger("migration")

    @classmethod
    def iter_plan(cls) -> Iterator[BaseMigration]:
        """Yield migrations in the flat catalog order (global numbering)."""
        for name in migration_loader:
            yield migration_loader[name]()

    @classmethod
    def check_numbering(cls) -> None:
        """
        Check the numbering convention of migration files.

        Repository migrations use sub-9000 numbers, custom (site)
        migrations use 9000+ numbers. Custom files with exact repository
        file names are shadows and are exempt from the check.
        """
        logger = logging.getLogger("migration")
        custom_path = Path(config.path.custom_path) if config.path.custom_path else None
        repo_names: set[str] = set()
        for path in config.get_customized_paths("migrations", prefer_custom=False):
            root = Path(path)
            is_custom = custom_path is not None and root.is_relative_to(custom_path)
            if not root.is_absolute() and not is_custom:
                root = config.noc_base / root
            if not root.is_dir():
                continue
            for f in sorted(root.glob("*.py")):
                if f.name == "__init__.py" or not f.name[:4].isdigit():
                    continue
                num = int(f.name[:4])
                if is_custom:
                    if num < 9000 and f.name not in repo_names:
                        logger.warning("Custom migration %s should use 9000+ numbering", f.name)
                else:
                    repo_names.add(f.name)
                    if num >= 9000:
                        logger.warning(
                            "Repository migration %s should use sub-9000 numbering", f.name
                        )

    def migrate(self) -> None:
        self.logger.info("Migrating")
        self.check_numbering()
        applied = self.get_history()
        # Apply all pending migrations
        for migration in self.iter_plan():
            name = migration.get_name()
            if migration.is_applied(applied):
                continue  # Already applied, skip
            self.logger.info("Applying %s", name)
            ts = dt.datetime.now()
            migration.migrate()
            delta = dt.datetime.now() - ts
            applied.add(name)
            self.hist_coll.insert_one({"name": name, "ts": ts, "duration": delta.total_seconds()})
        self.logger.info("Done")

    def get_history(self) -> set[str]:
        """
        Get set of performed migration names
        Returns:
            Result of get set of performed migration names.
        """
        self.convert_south_history()
        return {d["name"] for d in self.hist_coll.find({}, {"name": 1})}

    def convert_south_history(self) -> None:
        """
        Convert south_migrationhistory
        Returns:
            Result of convert south_migrationhistory.
        """
        # Third-party modules
        from django.db import connection

        cursor = connection.cursor()
        # Check south_migrationhistory is exists
        cursor.execute(
            "SELECT count(*) "
            "FROM pg_class "
            "WHERE relname = 'south_migrationhistory' AND relkind = 'r'"
        )
        count = cursor.fetchall()[0][0]
        if not count:
            return
        # Get legacy history
        self.logger.info("Migrating legacy history")
        cursor.execute(
            "SELECT app_name, migration, applied FROM south_migrationhistory ORDER BY id"
        )
        items = [{"name": f"{row[0]}.{row[1]}", "ts": row[2], "duration": 0.0} for row in cursor]
        # Convert legacy history
        self.hist_coll.insert_many(items)
        # Drop legacy history
        cursor.execute("DROP TABLE south_migrationhistory")
