# ----------------------------------------------------------------------
# Rename collections: drop legacy "noc." prefix
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration

RENAMES = {
    "noc.actioncommands": "actioncommands",
    "noc.actions": "actions",
    "noc.addresses": "addresses",
    "noc.alarmclassconfigs": "alarmclassconfigs",
    "noc.alarmclasses": "alarmclasses",
    "noc.alarmdiagnostic": "alarmdiagnostic",
    "noc.alarmdiagnosticconfig": "alarmdiagnosticconfig",
    "noc.alarmescalatons": "alarmescalatons",
    "noc.alarms.active": "alarms.active",
    "noc.alarms.archived": "alarms.archived",
    "noc.alarmseverities": "alarmseverities",
    "noc.gis.areas": "areas",
    "noc.audittrail": "audittrail",
    "noc.authldapdomain": "authldapdomain",
    "noc.bi_timestamps": "bi_timestamps",
    "noc.buildings": "buildings",
    "noc.caches.mongo": "caches",
    "noc.inv.capabilities": "capabilities",
    "noc.changes": "changes",
    "noc.cloneclassificationrules": "cloneclassificationrules",
    "noc.collectionstates": "collectionstates",
    "noc.connectionrules": "connectionrules",
    "noc.connectiontypes": "connectiontypes",
    "noc.coverage": "coverage",
    "noc.coveredbuildings": "coveredbuildings",
    "noc.coveredobjects": "coveredobjects",
    "noc.crashinfo": "crashinfo",
    "noc.credentialcheckrules": "credentialcheckrules",
    "noc.dashboardlayouts": "dashboardlayouts",
    "noc.dashboards": "dashboards",
    "noc.dialplans": "dialplans",
    "noc.inv.discovery_id": "discovery_id",
    "noc.divisions": "divisions",
    "noc.enumerations": "enumerations",
    "noc.eventclasses": "eventclasses",
    "noc.eventclassificationrules": "eventclassificationrules",
    "noc.events.active": "events.active",
    "noc.events.archive": "events.archive",
    "noc.events.failed": "events.failed",
    "noc.extnrilinks": "extnrilinks",
    "noc.favorites": "favorites",
    "noc.firmwarepolicy": "firmwarepolicy",
    "noc.firmwares": "firmwares",
    "noc.forwardinginstances": "forwardinginstances",
    "noc.geocodercache": "geocodercache",
    "noc.fm.ignorepatterns": "ignorepatterns",
    "noc.log.sa.interaction": "interaction",
    "noc.interface_profiles": "interface_profiles",
    "noc.interfaces": "interfaces",
    "noc.joblog": "joblog",
    "noc.layers": "layers",
    "noc.layerusersettings": "layerusersettings",
    "noc.links": "links",
    "noc.mac_log": "mac_log",
    "noc.macs": "macs",
    "noc.macvendors": "macvendors",
    "noc.maintenance": "maintenance",
    "noc.maintenancetype": "maintenancetype",
    "noc.mapsettings": "mapsettings",
    "noc.whois.asset.members": "members",
    "noc.metricscopes": "metricscopes",
    "noc.metrictypes": "metrictypes",
    "noc.mibaliases": "mibaliases",
    "noc.mibdata": "mibdata",
    "noc.mibpreferences": "mibpreferences",
    "noc.mibs": "mibs",
    "noc.modelinterfaces": "modelinterfaces",
    "noc.modelmappings": "modelmappings",
    "noc.modelprotectionprofile": "modelprotectionprofile",
    "noc.networksegmentprofiles": "networksegmentprofiles",
    "noc.networksegments": "networksegments",
    "noc.normative_documents": "normative_documents",
    "noc.numbercategories": "numbercategories",
    "noc.cache.object_status": "object_status",
    "noc.sa.objectcapabilities": "objectcapabilities",
    "noc.objectconfigurationrules": "objectconfigurationrules",
    "noc.objectconnections": "objectconnections",
    "noc.inv.objectconnectionscache": "objectconnectionscache",
    "noc.objectfacts": "objectfacts",
    "noc.objectfiles": "objectfiles",
    "noc.objectlog": "objectlog",
    "noc.objectmodels": "objectmodels",
    "noc.objects": "objects",
    "noc.oidaliases": "oidaliases",
    "noc.fm.outages": "outages",
    "noc.gis.overlays": "overlays",
    "noc.phonenumberprofiles": "phonenumberprofiles",
    "noc.phonenumbers": "phonenumbers",
    "noc.phonerangeprofiles": "phonerangeprofiles",
    "noc.phoneranges": "phoneranges",
    "noc.platforms": "platforms",
    "noc.pools": "pools",
    "noc.prefix_list_cache": "prefix_list_cache",
    "noc.profilecheckrules": "profilecheckrules",
    "noc.profiles": "profiles",
    "noc.fm.reboots": "reboots",
    "noc.remotesystem": "remotesystem",
    "noc.reports": "reports",
    "noc.reportsubscriptions": "reportsubscriptions",
    "noc.whois.origin.route": "route",
    "noc.serviceprofiles": "serviceprofiles",
    "noc.services": "services",
    "noc.servicesummary": "servicesummary",
    "noc.sla_probes": "sla_probes",
    "noc.sla_profiles": "sla_profiles",
    "noc.schedules.inv.discovery": "schedules.inv.discovery",
    "noc.slowops": "slowops",
    "noc.streets": "streets",
    "noc.subinterfaces": "subinterfaces",
    "noc.subscriberprofiles": "subscriberprofiles",
    "noc.subscribers": "subscribers",
    "noc.supplierprofiles": "supplierprofiles",
    "noc.suppliers": "suppliers",
    "noc.syntaxaliases": "syntaxaliases",
    "noc.tags": "tags",
    "noc.textindex": "textindex",
    "noc.ttsystem": "ttsystem",
    "noc.unknown_models": "unknown_models",
    "noc.fm.uptimes": "uptimes",
    "noc.userstate": "userstate",
    "noc.vendors": "vendors",
}

# Dynamic collections: per-scheduler job queues and gridvcs buckets
PREFIXES = ("noc.schedules.", "noc.gridvcs.")


class Migration(BaseMigration):
    """Rename the MongoDB collections.

    Drops the legacy noc prefix from the collection names.
    """

    def migrate(self) -> None:
        db = self.mongo_db
        for old, new in RENAMES.items():
            if db[old].find_one({}) is not None and db[new].find_one({}) is None:
                db[old].rename(new)
        for old in sorted(db.list_collection_names()):  # type: ignore[operator]
            if old.startswith(PREFIXES):
                new = old[4:]
                if db[old].find_one({}) is not None and db[new].find_one({}) is None:
                    db[old].rename(new)
