# ----------------------------------------------------------------------
# split object data
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Copy legacy configuration objects into the new tables.

    Copy the rows of the legacy cm_object table into the new cm_config, cm_dns
    and cm_prefixlist tables based on the handler class.
    """

    aliases = ["cm.0005_split_object_data"]

    def migrate(self) -> None:
        a_id = self.db.execute("SELECT id FROM sa_activator LIMIT 1")[0][0]
        for (
            handler_class_name,
            repo_path,
            profile_name,
            scheme,
            address,
            port,
            user,
            password,
            super_password,
            path,
        ) in self.db.execute(
            'SELECT handler_class_name,repo_path,profile_name,scheme,address,port,"user", '
            "password,super_password,remote_path "
            "FROM cm_object"
        ):
            if handler_class_name == "config":
                self.db.execute(
                    'INSERT INTO cm_config(repo_path,activator_id,profile_name,scheme,address,port,"user", '
                    "password,super_password,remote_path) "
                    "VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) ",
                    [
                        repo_path,
                        a_id,
                        profile_name,
                        scheme,
                        address,
                        port,
                        user,
                        password,
                        super_password,
                        path,
                    ],
                )
            elif handler_class_name == "dns":
                self.db.execute("INSERT INTO cm_dns(repo_path) VALUES(%s)", [repo_path])
            elif handler_class_name == "prefix-list":
                self.db.execute("INSERT INTO cm_prefixlist(repo_path) VALUES(%s)", [repo_path])
            else:
                msg = f"Unsupported handler_class_name='{handler_class_name}'"
                raise Exception(msg)
