# ----------------------------------------------------------------------
# ASProfile
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import bson

# NOC modules
from noc.core.migration.base import BaseMigration

# NOC module
from noc.core.model.fields import DocumentReferenceField


class Migration(BaseMigration):
    """Create the default AS profile.

    Create the default AS profile in MongoDB and add a mandatory profile
    reference to AS records.
    """

    aliases = ["peer.0041_asprofile"]

    def migrate(self) -> None:
        # Create default profile
        P_ID = "5ae04bcb45ce8300f385edb2"
        pcoll = self.mongo_db["asprofiles"]
        pcoll.insert_one(
            {"_id": bson.ObjectId(P_ID), "name": "default", "description": "Default Profile"}
        )
        # Create AS.profile
        self.db.add_column(
            "peer_as", "profile", DocumentReferenceField("peer.ASProfile", null=True, blank=True)
        )
        # Update profiles
        self.db.execute("UPDATE peer_as SET profile = %s", [P_ID])
        # Set profile not null
        self.db.execute("ALTER TABLE peer_as ALTER profile SET NOT NULL")
