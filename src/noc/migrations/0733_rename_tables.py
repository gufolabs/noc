# ----------------------------------------------------------------------
# Rename Postgres tables: drop legacy app prefixes
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Rename the PostgreSQL tables.

    Drops the legacy app prefix from the table names (for example,
    sa_managedobject -> managedobject). The M2M through tables keep
    their Django-generated names. The custom field registry rows are
    re-keyed from the old table names to the new ones.
    """

    RENAMES = {
        "aaa_usercontact": "usercontact",
        "auth_group": "group",
        "auth_user": "user",
        "cm_objectnotify": "objectnotify",
        "dns_dnsserver": "dnsserver",
        "dns_dnszone": "dnszone",
        "dns_dnszoneprofile": "dnszoneprofile",
        "dns_dnszonerecord": "dnszonerecord",
        "fm_alarmtrigger": "alarmtrigger",
        "fm_eventtrigger": "eventtrigger",
        "fm_ignoreeventrules": "ignoreeventrules",
        "ip_address": "ipaddress",
        "ip_addressrange": "addressrange",
        "ip_prefix": "prefix",
        "ip_prefixaccess": "prefixaccess",
        "ip_prefixbookmark": "prefixbookmark",
        "ip_vrf": "vrf",
        "ip_vrfgroup": "vrfgroup",
        "kb_kbentry": "kbentry",
        "kb_kbentryattachment": "kbentryattachment",
        "kb_kbentryhistory": "kbentryhistory",
        "kb_kbentrypreviewlog": "kbentrypreviewlog",
        "kb_kbentrytemplate": "kbentrytemplate",
        "kb_kbglobalbookmark": "kbglobalbookmark",
        "kb_kbuserbookmark": "kbuserbookmark",
        "main_customfield": "customfield",
        "main_customfieldenumgroup": "customfieldenumgroup",
        "main_customfieldenumvalue": "customfieldenumvalue",
        "main_databasestorage": "databasestorage",
        "main_language": "language",
        "main_mimetype": "mimetype",
        "main_notificationgroup": "notificationgroup",
        "main_notificationgroupsubscription": "notificationgroupsubscription",
        "main_notificationgroupusersettings": "notificationgroupusersettings",
        "main_permission": "permission",
        "main_prefixtable": "prefixtable",
        "main_prefixtableprefix": "prefixtableprefix",
        "main_resourcestate": "resourcestate",
        "main_style": "style",
        "main_systemnotification": "systemnotification",
        "main_systemtemplate": "systemtemplate",
        "main_template": "template",
        "main_timepattern": "timepattern",
        "main_timepatternterm": "timepatternterm",
        "peer_as": "as",
        "peer_asset": "asset",
        "peer_community": "community",
        "peer_communitytype": "communitytype",
        "peer_maintainer": "maintainer",
        "peer_organisation": "organisation",
        "peer_peer": "peer",
        "peer_peergroup": "peergroup",
        "peer_peeringpoint": "peeringpoint",
        "peer_peerprofile": "peerprofile",
        "peer_person": "person",
        "peer_rir": "rir",
        "project_project": "project",
        "sa_administrativedomain": "administrativedomain",
        "sa_authprofile": "authprofile",
        "sa_commandsnippet": "commandsnippet",
        "sa_groupaccess": "groupaccess",
        "sa_managedobject": "managedobject",
        "sa_managedobjectattribute": "managedobjectattribute",
        "sa_managedobjectprofile": "managedobjectprofile",
        "sa_managedobjectwatchers": "managedobjectwatchers",
        "sa_objectnotification": "objectnotification",
        "sa_objectstatus": "managedobjectstatus",
        "sa_useraccess": "useraccess",
    }

    def migrate(self) -> None:
        # Re-key custom field rows while the registry table still has
        # its old name. The column name is quoted: "table" is a
        # reserved word in PostgreSQL.
        qn = self.db.quote_name
        for old, new in self.RENAMES.items():
            self.db.execute(
                f"UPDATE main_customfield SET {qn('table')} = %s WHERE {qn('table')} = %s",
                (new, old),
            )
        # Rename the tables. Indexes, constraints and sequences move
        # with the table.
        for old, new in self.RENAMES.items():
            if self.db.has_table(old):
                self.db.execute(
                    f"ALTER TABLE {self.db.quote_name(old)} RENAME TO {self.db.quote_name(new)}"
                )
