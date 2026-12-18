# ----------------------------------------------------------------------
# migrate geodata
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import json

# Third-party modules
import bson
from pymongo import InsertOne
from pymongo.errors import BulkWriteError

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Copy geodata records to MongoDB.

    Copy geodata records from the gis_geodata PostgreSQL table into the geodata
    MongoDB collection, skipping the step when PostGIS is not present.
    """

    aliases = ["gis.0004_migrate_geodata"]

    def migrate(self) -> None:
        if (
            self.db.execute(
                """
                select count(*) from pg_class where relname='gis_geodata'
                """
            )[0][0]
            == 0
        ):
            return  # No PostGIS
        c = self.mongo_db["noc.geodata"]
        bulk = []
        for layer, label, object, data in self.db.execute(
            """
            SELECT layer, label, object, ST_AsGeoJSON(data)
            FROM gis_geodata
        """
        ):
            data = json.loads(data)
            bulk.append(
                InsertOne(
                    {
                        "layer": bson.ObjectId(layer),
                        "object": bson.ObjectId(object),
                        "label": label,
                        "data": data,
                    }
                )
            )
        if bulk:
            print("Commiting changes to database")
            try:
                c.bulk_write(bulk)
                print("Database has been synced")
            except BulkWriteError as e:
                print(("Bulk write error: '%s'", e.details))
                print("Stopping check")
