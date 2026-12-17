# ----------------------------------------------------------------------
# event repeat
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add event repeat suppression.

    Add event repeat suppression: create the EventRepeat and EventClassVar
    tables, move event class variables from a comma-separated field to
    dedicated records and add suppression settings to the event class.
    """

    aliases = ["fm.0007_event_repeat"]

    def migrate(self) -> None:
        # Mock Models
        Event = self.db.mock_model(model_name="Event", db_table="fm_event")

        # Model 'EventRepeat'
        self.db.create_table(
            "fm_eventrepeat",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("event", models.ForeignKey(Event, on_delete=models.CASCADE)),
                ("timestamp", models.DateTimeField()),
            ),
        )
        # Mock Models
        EventClass = self.db.mock_model(model_name="EventClass", db_table="fm_eventclass")

        # Model 'EventClassVar'
        self.db.create_table(
            "fm_eventclassvar",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                (
                    "event_class",
                    models.ForeignKey(EventClass, on_delete=models.CASCADE),
                ),
                ("name", models.CharField(max_length=64)),
                ("required", models.BooleanField(default=True)),
                ("repeat_suppression", models.BooleanField(default=False)),
            ),
        )
        self.db.create_index("fm_eventclassvar", ["event_class_id", "name"], unique=True)

        self.db.add_column(
            "fm_eventclass",
            "repeat_suppression",
            models.BooleanField(default=False),
        )
        self.db.add_column(
            "fm_eventclass",
            "repeat_suppression_interval",
            models.IntegerField(default=3600),
        )
        # Migrate variables
        for id, vars in self.db.execute("SELECT id,variables FROM fm_eventclass"):
            if vars:
                for v in [v.strip() for v in vars.split(",")]:
                    self.db.execute(
                        """INSERT INTO fm_eventclassvar(event_class_id,name,required,repeat_suppression)
                           VALUES(%s,%s,true,false)""",
                        [id, v],
                    )
        self.db.delete_column("fm_eventclass", "variables")
