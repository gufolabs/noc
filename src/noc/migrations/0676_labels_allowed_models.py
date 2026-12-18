# ----------------------------------------------------------------------
# Move enable label setting to allow_models
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from pymongo import UpdateOne

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.models import LABEL_MODELS


class Migration(BaseMigration):
    """Replace label model flags with a list.

    Replace the per-model enable flags of labels in MongoDB with a list of
    allowed models.
    """

    aliases = ["main.0069_labels_allowed_models"]

    def migrate(self) -> None:
        l_coll = self.mongo_db["labels"]
        bulk = []
        setting_map = {v: k for k, v in LABEL_MODELS.items()}
        unset_s = dict.fromkeys(LABEL_MODELS.values(), 1)
        for ll in l_coll.find():
            allow_models = [setting_map[ff] for ff in setting_map if ll.get(ff)]
            bulk.append(
                UpdateOne(
                    {"_id": ll["_id"]}, {"$set": {"allow_models": allow_models}, "$unset": unset_s}
                )
            )
        if bulk:
            l_coll.bulk_write(bulk)
