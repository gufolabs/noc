# ----------------------------------------------------------------------
# as profile
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import DocumentReferenceField


class Migration(BaseMigration):
    """Convert the peering point profile to a reference.

    Replace the profile_name text of peering points with a reference to profile
    records in MongoDB and drop the legacy column.
    """

    aliases = ["peer.0040_peeringpoint_profile"]

    def migrate(self) -> None:
        # Get profile record mappings
        pcoll = self.mongo_db["noc.profiles"]
        pmap = {}  # name -> id
        for d in pcoll.find({}, {"_id": 1, "name": 1}):
            pmap[d["name"]] = str(d["_id"])
        # Create .profile column
        self.db.add_column(
            "peer_peeringpoint",
            "profile",
            DocumentReferenceField("sa.Profile", null=True, blank=True),
        )
        # Update profiles
        for (p,) in list(self.db.execute("SELECT DISTINCT profile_name FROM peer_peeringpoint")):
            self.db.execute(
                """
            UPDATE peer_peeringpoint
            SET profile = %s
            WHERE profile_name = %s
            """,
                [pmap.get(p, pmap["Generic.Host"]), p],
            )
        # Set profile as not null
        self.db.execute("ALTER TABLE peer_peeringpoint ALTER profile SET NOT NULL")
        # Drop legacy profile_name
        self.db.delete_column("peer_peeringpoint", "profile_name")
