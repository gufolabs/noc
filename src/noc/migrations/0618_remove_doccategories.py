# ----------------------------------------------------------------------
# Remove DocCategory collection and category fields
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import logging

# NOC modules
from noc.core.migration.base import BaseMigration

logger = logging.getLogger("migration")

DOC_CATEGORIES = "noc.doccategories"

# Collections that had the category ObjectIdField
CATEGORY_OWNERS = [
    "facades",
    "noc.alarmclasses",
    "noc.connectiontypes",
    "noc.eventclasses",
    "noc.eventclassificationrules",
    "noc.inv.capabilities",
    "noc.metrictypes",
    "noc.objectmodels",
    "noc.profilecheckrules",
]


class Migration(BaseMigration):
    """Drop the DocCategory collection.

    Unset the legacy category fields on the owning collections
    and drop the DocCategory collection.

    Categories are now derived from document names
    (everything up to the last " | " separator), so no
    separate category entity is required.
    """

    aliases = ["fm.0067_remove_doccategories"]

    def migrate(self) -> None:
        for coll in CATEGORY_OWNERS:
            r = self.mongo_db[coll].update_many({}, {"$unset": {"category": ""}})
            if r.modified_count:
                logger.info("Unset category on %s: %d", coll, r.modified_count)
        self.mongo_db[DOC_CATEGORIES].drop()
        logger.info("Dropped %s", DOC_CATEGORIES)
