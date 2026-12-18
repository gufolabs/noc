# ----------------------------------------------------------------------
# set probe credentials
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import os
from pathlib import Path

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the noc-probe user and storage.

    Create the noc-probe user and assign the probe a storage and credentials
    when not configured yet.
    """

    aliases = ["pm.0008_set_probe_credentials"]

    def migrate(self) -> None:
        PROBEUSER = "noc-probe"
        mdb = self.mongo_db
        # Check probe has no storage and credentials
        if mdb["noc.pm.probe"].count_documents({}) != 1:
            return
        p = mdb["noc.pm.probe"].find_one({})
        assert p is not None
        if p.get("storage") or p.get("user"):
            return
        # Check user probe is not exists
        if (
            self.db.execute("SELECT COUNT(*) FROM auth_user WHERE username=%s", [PROBEUSER])[0][0]
            > 0
        ):
            return
        # Check ./noc user is valid command
        if not Path("main/management/commands/user.py").exists():
            return
        # Check ./scripts/set-conf.py is exists
        if not Path("scripts/set-conf.py").exists():
            return
        # Check probe config is exists
        if not Path("etc/noc-probe.conf").exists():
            return
        # Create user and set config
        os.system(f"./scripts/set-conf.py etc/noc-probe.conf autoconf user {PROBEUSER}")
        r = os.system(
            f"PW=`./noc user --add --username={PROBEUSER} --email=test@example.com --template=probe --pwgen` &&"
            "./scripts/set-conf.py etc/noc-probe.conf autoconf passwd $PW"
        )
        if r != 0:
            # Python modules
            import sys

            sys.stderr.write("\nCannot create probe user. Terminating\n")
            sys.exit(1)
        uid = self.db.execute("SELECT id FROM auth_user WHERE username=%s", [PROBEUSER])[0][0]
        s = mdb["noc.pm.storages"].find_one({})
        assert s is not None
        sid = s["_id"]
        mdb["noc.pm.probe"].update_many({}, {"$set": {"storage": sid, "user": uid}})
