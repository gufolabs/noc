# ----------------------------------------------------------------------
# i18n
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from pymongo import UpdateOne
from pymongo.errors import BulkWriteError

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Flatten alarm class i18n text fields.

    Flatten the per-language text field of alarm and event class documents into
    top-level template fields.
    """

    aliases = ["fm.0041_i18n"]

    def migrate(self) -> None:
        db = self.mongo_db
        for c in (db["noc.alarmclasses"], db["noc.eventclasses"]):
            bulk = []
            for d in c.find({}):
                text = d["text"]["en"]
                bulk.append(
                    UpdateOne(
                        {"_id": d["_id"]},
                        {
                            "$set": {
                                "subject_template": text["subject_template"],
                                "body_template": text["body_template"],
                                "symptoms": text["symptoms"],
                                "probable_causes": text["probable_causes"],
                                "recommended_actions": text["recommended_actions"],
                            },
                            "$unset": {"text": ""},
                        },
                    )
                )
            if bulk:
                print("Commiting changes to database")
                try:
                    db["noc.fm.uptimes"].bulk_write(bulk)
                    print("Database has been synced")
                except BulkWriteError as e:
                    print(("Bulk write error: '%s'", e.details))
                    print("Stopping check")
