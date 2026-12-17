# ----------------------------------------------------------------------
# default colors
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration

COLORS = {
    "CRITICAL": ("#BB0000", "#FFDDCC"),
    "MAJOR": ("#BB0000", "#FFEEDD"),
    "MINOR": ("#BB0000", "#FFFFBB"),
    "WARNING": ("#BB0000", "#FFFFDD"),
    "NORMAL": ("#BB0000", "#A8C2C2"),
    "INFO": ("#BB0000", "#DCF3F3"),
    "DEFAULT": ("#FFFF00", "#643200"),
}


class Migration(BaseMigration):
    """Set the default event priority colors.

    Set the default font and background colors for the built-in event
    priorities.
    """

    aliases = ["fm.0005_default_colors"]

    def migrate(self) -> None:
        for p, colors in COLORS.items():
            font, bg = colors
            r = self.db.execute(
                "SELECT id,font_color,background_color FROM fm_eventpriority WHERE name=%s", [p]
            )
            if len(r) == 1:
                pid, dbf, _dbg = r[0]
                if not dbf:
                    self.db.execute(
                        "UPDATE fm_eventpriority SET font_color=%s WHERE id=%s", [font, pid]
                    )
                if not dbf:
                    self.db.execute(
                        "UPDATE fm_eventpriority SET background_color=%s WHERE id=%s", [bg, pid]
                    )
