# ----------------------------------------------------------------------
# BaseMigration
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from gufo.loader import Loader

# NOC modules
from noc.config import config
from noc.core.mongo.connection import Database, get_db

from .db import db


class BaseMigration:
    db = db
    aliases: list[str] | None = None

    def __str__(self) -> str:
        return self.get_name()

    def is_applied(self, applied: set[str]) -> bool:
        """
        Check if migration is applied.

        Args:
            applied: Set of already applied migrations.

        Returns:
            True: if migration is already applied.
        """
        return self.get_name() in applied or (
            bool(self.aliases) and any(a in applied for a in (self.aliases or []))
        )

    @classmethod
    def get_name(cls) -> str:
        # Flat catalog: name is the module name inside noc.migrations
        return cls.__module__.rsplit(".", 1)[1]

    @property
    def mongo_db(self) -> Database:
        return get_db()

    def migrate(self) -> None:
        """Actual migration code."""


migration_loader: Loader[type[BaseMigration]] = Loader[type[BaseMigration]](
    bases=list(config.iter_customized_bases("noc.migrations", prefer_custom=True))
)
