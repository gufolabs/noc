# ----------------------------------------------------------------------
# refresh config
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the Refresh Config trigger.

    Create the refresh_config PyRule and the Refresh Config event trigger using
    it.
    """

    aliases = ["fm.0036_refresh_config"]

    def migrate(self) -> None:
        if (
            self.db.execute("SELECT COUNT(*) FROM main_pyrule WHERE name=%s", ["refresh_config"])[
                0
            ][0]
            == 0
        ):
            self.db.execute(
                """INSERT INTO main_pyrule(name, interface, description, text, changed)
                       VALUES(%s, %s, %s, %s, %s)""",
                (
                    "refresh_config",
                    "IEventTrigger",
                    "stub",
                    "@pyrule\ndef refresh_config(event):\n    pass",
                    dt.datetime.now(),
                ),
            )
        r_id = self.db.execute("SELECT id FROM main_pyrule WHERE name = %s", ["refresh_config"])[0][
            0
        ]
        self.db.execute(
            """INSERT INTO fm_eventtrigger(name, is_enabled, event_class_re, pyrule_id)
                   VALUES(%s, %s, %s, %s)
                   """,
            ["Refresh Config", True, r"Config \| Config Changed", r_id],
        )
