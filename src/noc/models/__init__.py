# ---------------------------------------------------------------------
# NOC models lazy loading and utilities
# ---------------------------------------------------------------------
# TESTS: ALLOW_NON_EMPTY_INIT
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import importlib
import logging
from collections.abc import Iterable

# Third-party modules
from bson import ObjectId
from django.db.models import Model as DjangoModel
from mongoengine.document import Document

# NOC modules
from noc.core.model.base import NOCModel

logger = logging.getLogger(__name__)

DB_MODEL_INSTANCE = DjangoModel | Document
DB_MODEL_TYPE = type[NOCModel] | type[Document]


def is_document(obj: DB_MODEL_INSTANCE | DB_MODEL_TYPE) -> bool:
    """
    Check object is mongoengine document.

    Args:
        obj: Django model instance or mongoengine document.

    Returns:
        True: if obj is document.
    """
    return getattr(obj, "_is_document", False)


def get_model(model_id: str) -> DB_MODEL_TYPE:
    """
    Returns model/document class for given model id
    """
    m = _MCACHE.get(model_id)
    if not m:
        assert model_id in _MODELS, f"Invalid model id: {model_id}"
        logger.debug("Loading model %s", model_id)
        mp = _MODELS[model_id]
        mod_name, cls_name = mp.rsplit(".", 1)
        mod = importlib.import_module(mod_name)
        m = getattr(mod, cls_name)
        _MCACHE[model_id] = m
    return m


def get_object(model_id: str, object_id: int | str | ObjectId) -> DB_MODEL_INSTANCE | None:
    """Retrieve an object by its ID.

    Args:
        model_id: Model identifier used to resolve the database model.
        object_id: Unique identifier of the object.

    Returns:
        The object instance if found, or None if no matching object exists.

    Raises:
        AssertionError: If the model cannot be resolved.
    """
    m = get_model(model_id)
    return m.objects.filter(id=object_id).first()


def load_models() -> None:
    for alias in _MODELS:
        get_model(alias)


def iter_model_id() -> Iterable[str]:
    """
    Iterate all model ids
    """
    yield from _MODELS


# Model cache: model_id -> class
_MCACHE: dict[str, DB_MODEL_TYPE] = {}

_MODELS = {
    # aaa models
    "aaa.APIKey": "noc.models.apikey.APIKey",
    "aaa.Group": "noc.models.group.Group",
    "aaa.ModelProtectionProfile": "noc.models.modelprotectionprofile.ModelProtectionProfile",
    "aaa.Permission": "noc.models.permission.Permission",
    "aaa.User": "noc.models.user.User",
    "aaa.UserContact": "noc.models.usercontact.UserContact",
    # main models
    "main.APIToken": "noc.models.apitoken.APIToken",
    "main.AuditTrail": "noc.models.audittrail.AuditTrail",
    "main.AuthLDAPDomain": "noc.models.authldapdomain.AuthLDAPDomain",
    "main.Avatar": "noc.models.avatar.Avatar",
    "main.CHPolicy": "noc.models.chpolicy.CHPolicy",
    "main.CronTab": "noc.models.crontab.CronTab",
    "main.CustomField": "noc.models.customfield.CustomField",
    "main.CustomFieldEnumGroup": "noc.models.customfieldenumgroup.CustomFieldEnumGroup",
    "main.CustomFieldEnumValue": "noc.models.customfieldenumvalue.CustomFieldEnumValue",
    "main.DatabaseStorage": "noc.models.databasestorage.DatabaseStorage",
    "main.DataStreamConfig": "noc.models.datastreamconfig.DataStreamConfig",
    "main.ExtStorage": "noc.models.extstorage.ExtStorage",
    "main.Favorites": "noc.models.favorites.Favorites",
    "main.Glyph": "noc.models.glyph.Glyph",
    "main.ImageStore": "noc.models.imagestore.ImageStore",
    "main.Handler": "noc.models.handler.Handler",
    "main.Language": "noc.models.language.Language",
    "main.MessageRoute": "noc.models.messageroute.MessageRoute",
    "main.MetricStream": "noc.models.metricstream.MetricStream",
    "main.MIMEType": "noc.models.mimetype.MIMEType",
    "main.NotificationGroup": "noc.models.notificationgroup.NotificationGroup",
    "main.NotificationGroupUserSettings": "noc.models.partials.notificationgroupusersettings.NotificationGroupUserSettings",
    "main.NotificationGroupSubscription": "noc.models.partials.notificationgroupsubscription.NotificationGroupSubscription",
    "main.Pool": "noc.models.pool.Pool",
    "main.PrefixTable": "noc.models.prefixtable.PrefixTable",
    "main.PyRule": "noc.models.pyrule.PyRule",
    "main.Label": "noc.models.label.Label",
    "main.RemoteSystem": "noc.models.remotesystem.RemoteSystem",
    "main.Report": "noc.models.report.Report",
    "main.ReportSubscription": "noc.models.reportsubscription.ReportSubscription",
    "main.ResourceState": "noc.models.resourcestate.ResourceState",
    "main.ModelTemplate": "noc.models.modeltemplate.ModelTemplate",
    "main.SlowOp": "noc.models.slowop.SlowOp",
    "main.Style": "noc.models.style.Style",
    "main.SystemNotification": "noc.models.systemnotification.SystemNotification",
    "main.SystemTemplate": "noc.models.systemtemplate.SystemTemplate",
    "main.Template": "noc.models.template.Template",
    "main.TextIndex": "noc.models.textindex.TextIndex",
    "main.TimePattern": "noc.models.timepattern.TimePattern",
    "main.TimePatternTerm": "noc.models.timepatternterm.TimePatternTerm",
    "main.UserState": "noc.models.userstate.UserState",
    # project models
    "project.Project": "noc.models.project.Project",
    # gis models
    "gis.Address": "noc.models.address.Address",
    "gis.Area": "noc.models.area.Area",
    "gis.Building": "noc.models.building.Building",
    "gis.Division": "noc.models.division.Division",
    "gis.Layer": "noc.models.layer.Layer",
    "gis.LayerUserSettings": "noc.models.layerusersettings.LayerUserSettings",
    "gis.Overlay": "noc.models.overlay.Overlay",
    "gis.Street": "noc.models.street.Street",
    # inv models
    "inv.AllocationGroup": "noc.models.allocationgroup.AllocationGroup",
    "inv.BioSegTrial": "noc.models.biosegtrial.BioSegTrial",
    "inv.Capability": "noc.models.capability.Capability",
    "inv.Channel": "noc.models.channel.Channel",
    "inv.ConfiguredMap": "noc.models.configuredmap.ConfiguredMap",
    "inv.ConnectionRule": "noc.models.connectionrule.ConnectionRule",
    "inv.ConnectionType": "noc.models.connectiontype.ConnectionType",
    "inv.Coverage": "noc.models.coverage.Coverage",
    "inv.CoveredBuilding": "noc.models.coveredbuilding.CoveredBuilding",
    "inv.CoveredObject": "noc.models.coveredobject.CoveredObject",
    "inv.CPE": "noc.models.cpe.CPE",
    "inv.CPEProfile": "noc.models.cpeprofile.CPEProfile",
    "inv.DiscoveryID": "noc.models.discoveryid.DiscoveryID",
    "inv.Endpoint": "noc.models.endpoint.Endpoint",
    "inv.ExtNRILink": "noc.models.extnrilink.ExtNRILink",
    "inv.Facade": "noc.models.facade.Facade",
    "inv.Firmware": "noc.models.firmware.Firmware",
    "inv.FirmwarePolicy": "noc.models.firmwarepolicy.FirmwarePolicy",
    "inv.ForwardingInstance": "noc.models.forwardinginstance.ForwardingInstance",
    "inv.IfDescPatterns": "noc.models.ifdescpatterns.IfDescPatterns",
    "inv.Interface": "noc.models.interface.Interface",
    "inv.InterfaceProfile": "noc.models.interfaceprofile.InterfaceProfile",
    "inv.Link": "noc.models.link.Link",
    "inv.MACBlacklist": "noc.models.macblacklist.MACBlacklist",
    "inv.MACDB": "noc.models.macdb.MACDB",
    "inv.MACLog": "noc.models.maclog.MACLog",
    "inv.MapSettings": "noc.models.mapsettings.MapSettings",
    "inv.ModelConnectionsCache": "noc.models.partials.modelconnectionscache.ModelConnectionsCache",
    "inv.ModelInterface": "noc.models.modelinterface.ModelInterface",
    "inv.ModelMapping": "noc.models.modelmapping.ModelMapping",
    "inv.NetworkSegment": "noc.models.networksegment.NetworkSegment",
    "inv.NetworkSegmentProfile": "noc.models.networksegmentprofile.NetworkSegmentProfile",
    "inv.Object": "noc.models.object.Object",
    "inv.ObjectConnection": "noc.models.objectconnection.ObjectConnection",
    "inv.ObjectFile": "noc.models.objectfile.ObjectFile",
    "inv.ObjectLog": "noc.models.objectlog.ObjectLog",
    "inv.ObjectModel": "noc.models.objectmodel.ObjectModel",
    "inv.Platform": "noc.models.platform.Platform",
    "inv.Protocol": "noc.models.protocol.Protocol",
    "inv.ResourcePool": "noc.models.resourcepool.ResourcePool",
    "inv.Sensor": "noc.models.sensor.Sensor",
    "inv.SensorProfile": "noc.models.sensor.SensorProfile",
    "inv.SubInterface": "noc.models.subinterface.SubInterface",
    "inv.TechDomain": "noc.models.techdomain.TechDomain",
    "inv.Technology": "noc.models.technology.Technology",
    "inv.ResourceGroup": "noc.models.resourcegroup.ResourceGroup",
    "inv.UnknownModel": "noc.models.unknownmodel.UnknownModel",
    "inv.Vendor": "noc.models.vendor.Vendor",
    # sa models
    "sa.Action": "noc.models.action.Action",
    "sa.ActionCommands": "noc.models.actioncommands.ActionCommands",
    "sa.AdministrativeDomain": "noc.models.administrativedomain.AdministrativeDomain",
    "sa.AuthProfile": "noc.models.authprofile.AuthProfile",
    "sa.CapsProfile": "noc.models.capsprofile.CapsProfile",
    "sa.CommandSnippet": "noc.models.commandsnippet.CommandSnippet",
    "sa.CPEStatus": "noc.models.cpestatus.CPEStatus",
    "sa.CredentialCheckRule": "noc.models.credentialcheckrule.CredentialCheckRule",
    "sa.DiscoveredObject": "noc.models.discoveredobject.DiscoveredObject",
    "sa.GroupAccess": "noc.models.groupaccess.GroupAccess",
    "sa.InteractionLog": "noc.models.interactionlog.InteractionLog",
    "sa.Job": "noc.models.job.Job",
    "sa.ManagedObject": "noc.models.managedobject.ManagedObject",
    "sa.ManagedObjectAttribute": "noc.models.partials.managedobjectattribute.ManagedObjectAttribute",
    "sa.ManagedObjectProfile": "noc.models.managedobjectprofile.ManagedObjectProfile",
    "sa.ObjectNotification": "noc.models.objectnotification.ObjectNotification",
    "sa.ObjectDiagnosticConfig": "noc.models.objectdiagnosticconfig.ObjectDiagnosticConfig",
    "sa.ObjectDiscoveryRule": "noc.models.objectdiscoveryrule.ObjectDiscoveryRule",
    "sa.ObjectStatus": "noc.models.objectstatus.ObjectStatus",
    "sa.Profile": "noc.models.profile.Profile",
    "sa.ProfileCheckRule": "noc.models.profilecheckrule.ProfileCheckRule",
    "sa.ReactionRule": "noc.models.reactionrule.ReactionRule",
    "sa.Service": "noc.models.service.Service",
    "sa.ServiceInstance": "noc.models.serviceinstance.ServiceInstance",
    "sa.ServiceProfile": "noc.models.serviceprofile.ServiceProfile",
    "sa.ServiceSummary": "noc.models.servicesummary.ServiceSummary",
    "sa.UserAccess": "noc.models.useraccess.UserAccess",
    # fm models
    "fm.ActiveAlarm": "noc.models.activealarm.ActiveAlarm",
    "fm.ActiveEvent": "noc.models.activeevent.ActiveEvent",
    "fm.AlarmClass": "noc.models.alarmclass.AlarmClass",
    "fm.AlarmClassConfig": "noc.models.alarmclassconfig.AlarmClassConfig",
    "fm.AlarmDiagnosticConfig": "noc.models.alarmdiagnosticconfig.AlarmDiagnosticConfig",
    "fm.AlarmEscalation": "noc.models.alarmescalation.AlarmEscalation",
    "fm.AlarmRule": "noc.models.alarmrule.AlarmRule",
    "fm.AlarmSeverity": "noc.models.alarmseverity.AlarmSeverity",
    "fm.AlarmTrigger": "noc.models.alarmtrigger.AlarmTrigger",
    "fm.ArchivedAlarm": "noc.models.archivedalarm.ArchivedAlarm",
    "fm.ArchivedEvent": "noc.models.archivedevent.ArchivedEvent",
    "fm.CloneClassificationRule": "noc.models.cloneclassificationrule.CloneClassificationRule",
    "fm.Enumeration": "noc.models.enumeration.Enumeration",
    "fm.Escalation": "noc.models.escalation.Escalation",
    "fm.EscalationProfile": "noc.models.escalationprofile.EscalationProfile",
    "fm.EventClass": "noc.models.eventclass.EventClass",
    "fm.EventClassificationRule": "noc.models.eventclassificationrule.EventClassificationRule",
    "fm.EventTrigger": "noc.models.eventtrigger.EventTrigger",
    "fm.FailedEvent": "noc.models.failedevent.FailedEvent",
    "fm.IgnoreEventRules": "noc.models.ignoreeventrules.IgnoreEventRules",
    "fm.IgnorePattern": "noc.models.ignorepattern.IgnorePattern",
    "fm.MIB": "noc.models.mib.MIB",
    "fm.MIBAlias": "noc.models.mibalias.MIBAlias",
    "fm.MIBData": "noc.models.mibdata.MIBData",
    "fm.MIBPreference": "noc.models.mibpreference.MIBPreference",
    "fm.OIDAlias": "noc.models.oidalias.OIDAlias",
    "fm.Outage": "noc.models.outage.Outage",
    "fm.Reboot": "noc.models.reboot.Reboot",
    "fm.SyntaxAlias": "noc.models.syntaxalias.SyntaxAlias",
    "fm.TTSystem": "noc.models.ttsystem.TTSystem",
    "fm.Uptime": "noc.models.uptime.Uptime",
    # pm models
    "pm.Agent": "noc.models.agent.Agent",
    "pm.AgentProfile": "noc.models.agent.AgentProfile",
    "pm.Scale": "noc.models.scale.Scale",
    "pm.MeasurementUnits": "noc.models.measurementunits.MeasurementUnits",
    "pm.MetricAction": "noc.models.metricaction.MetricAction",
    "pm.MetricRule": "noc.models.metricrule.MetricRule",
    "pm.MetricScope": "noc.models.metricscope.MetricScope",
    "pm.MetricType": "noc.models.metrictype.MetricType",
    "pm.ThresholdProfile": "noc.models.thresholdprofile.ThresholdProfile",
    # cm models
    "cm.ConfDBQuery": "noc.models.confdbquery.ConfDBQuery",
    "cm.InterfaceValidationPolicy": "noc.models.interfacevalidationpolicy.InterfaceValidationPolicy",
    "cm.ObjectNotify": "noc.models.objectnotify.ObjectNotify",
    "cm.ObjectValidationPolicy": "noc.models.objectvalidationpolicy.ObjectValidationPolicy",
    # ip models
    "ip.Address": "noc.models.ipaddress.IPAddress",
    "ip.AddressProfile": "noc.models.addressprofile.AddressProfile",
    "ip.AddressRange": "noc.models.addressrange.AddressRange",
    "ip.Prefix": "noc.models.prefix.Prefix",
    "ip.PrefixAccess": "noc.models.prefixaccess.PrefixAccess",
    "ip.PrefixBookmark": "noc.models.prefixbookmark.PrefixBookmark",
    "ip.PrefixProfile": "noc.models.prefixprofile.PrefixProfile",
    "ip.VRF": "noc.models.vrf.VRF",
    "ip.VRFGroup": "noc.models.vrfgroup.VRFGroup",
    # vc models
    "vc.L2DomainProfile": "noc.models.l2domainprofile.L2DomainProfile",
    "vc.L2Domain": "noc.models.l2domain.L2Domain",
    "vc.VLANProfile": "noc.models.vlanprofile.VLANProfile",
    "vc.VLANFilter": "noc.models.vlanfilter.VLANFilter",
    "vc.VLANTemplate": "noc.models.vlantemplate.VLANTemplate",
    "vc.VLAN": "noc.models.vlan.VLAN",
    "vc.VPNProfile": "noc.models.vpnprofile.VPNProfile",
    "vc.VPN": "noc.models.vpn.VPN",
    # dns models
    "dns.DNSServer": "noc.models.dnsserver.DNSServer",
    "dns.DNSZone": "noc.models.dnszone.DNSZone",
    "dns.DNSZoneProfile": "noc.models.dnszoneprofile.DNSZoneProfile",
    "dns.DNSZoneRecord": "noc.models.dnszonerecord.DNSZoneRecord",
    # peer models
    "peer.ASProfile": "noc.models.asprofile.ASProfile",
    "peer.AS": "noc.models.asn.AS",
    "peer.ASSet": "noc.models.asset.ASSet",
    "peer.Community": "noc.models.community.Community",
    "peer.CommunityType": "noc.models.communitytype.CommunityType",
    "peer.Maintainer": "noc.models.maintainer.Maintainer",
    "peer.Organisation": "noc.models.organisation.Organisation",
    "peer.Peer": "noc.models.peer.Peer",
    "peer.PeerProfile": "noc.models.peerprofile.PeerProfile",
    "peer.PeeringPoint": "noc.models.peeringpoint.PeeringPoint",
    "peer.Person": "noc.models.person.Person",
    "peer.PrefixListCache": "noc.models.prefixlistcache.PrefixListCache",
    "peer.RIR": "noc.models.rir.RIR",
    "peer.WhoisASSetMembers": "noc.models.whoisassetmembers.WhoisASSetMembers",
    "peer.WhoisOriginRoute": "noc.models.whoisoriginroute.WhoisOriginRoute",
    # kb models
    "kb.KBEntry": "noc.models.kbentry.KBEntry",
    "kb.KBEntryAttachment": "noc.models.kbentryattachment.KBEntryAttachment",
    "kb.KBEntryHistory": "noc.models.kbentryhistory.KBEntryHistory",
    "kb.KBEntryPreviewLog": "noc.models.kbentrypreviewlog.KBEntryPreviewLog",
    "kb.KBEntryTemplate": "noc.models.kbentrytemplate.KBEntryTemplate",
    "kb.KBGlobalBookmark": "noc.models.kbglobalbookmark.KBGlobalBookmark",
    "kb.KBUserBookmark": "noc.models.kbuserbookmark.KBUserBookmark",
    # Maintenance
    "maintenance.Maintenance": "noc.models.maintenance.Maintenance",
    "maintenance.MaintenanceType": "noc.models.maintenancetype.MaintenanceType",
    # support models
    "support.Crashinfo": "noc.models.crashinfo.Crashinfo",
    # crm models
    "crm.SubscriberProfile": "noc.models.subscriberprofile.SubscriberProfile",
    "crm.SupplierProfile": "noc.models.supplierprofile.SupplierProfile",
    "crm.Subscriber": "noc.models.subscriber.Subscriber",
    "crm.Supplier": "noc.models.supplier.Supplier",
    # sla models
    "sla.SLAProfile": "noc.models.slaprofile.SLAProfile",
    "sla.SLAProbe": "noc.models.slaprobe.SLAProbe",
    # bi models
    "bi.DashboardLayout": "noc.bi.models.dashboardlayout.DashboardLayout",
    "bi.Dashboard": "noc.bi.models.dashboard.Dashboard",
    # phone models
    "phone.DialPlan": "noc.models.dialplan.DialPlan",
    "phone.NumberCategory": "noc.models.numbercategory.NumberCategory",
    "phone.PhoneNumber": "noc.models.phonenumber.PhoneNumber",
    "phone.PhoneNumberProfile": "noc.models.phonenumberprofile.PhoneNumberProfile",
    "phone.PhoneRange": "noc.models.phonerange.PhoneRange",
    "phone.PhoneRangeProfile": "noc.models.phonerangeprofile.PhoneRangeProfile",
    # wf models
    "wf.Workflow": "noc.models.workflow.Workflow",
    "wf.State": "noc.models.state.State",
    "wf.Transition": "noc.models.transition.Transition",
    "wf.WFMigration": "noc.models.wfmigration.WFMigration",
}

FTS_MODELS = ["ip.Address", "ip.Prefix", "ip.VRF", "sa.ManagedObject", "cpe.CPE"]

COLLECTIONS = [
    "main.Template",
    "main.Handler",
    "main.Label",
    "wf.Workflow",
    "wf.State",
    "wf.Transition",
    "wf.WFMigration",
    "main.Glyph",
    "fm.SyntaxAlias",
    "sa.Profile",
    "sa.Action",
    "inv.Capability",
    "pm.Scale",
    "pm.MeasurementUnits",
    "pm.MetricScope",
    "pm.MetricType",
    "pm.MetricAction",
    "fm.Enumeration",
    "inv.Facade",
    "inv.ConnectionRule",
    "inv.ConnectionType",
    "inv.Vendor",
    "inv.Platform",
    "inv.Firmware",
    "inv.MACBlacklist",
    "inv.TechDomain",
    "fm.MIBAlias",
    "gis.Layer",
    "fm.OIDAlias",
    "inv.Technology",
    "inv.Protocol",
    "fm.MIBPreference",
    "inv.ModelInterface",
    "fm.AlarmSeverity",
    "sa.ActionCommands",
    "inv.ObjectModel",
    "fm.AlarmClass",
    "fm.EventClass",
    "fm.EventClassificationRule",
    "fm.CloneClassificationRule",
    "sa.ProfileCheckRule",
    "pm.ThresholdProfile",
    "bi.DashboardLayout",
    "bi.Dashboard",
    "cm.ConfDBQuery",
    "main.Report",
    "main.ModelTemplate",
    "sa.ObjectDiscoveryRule",
]

# Model -> Setting
LABEL_MODELS = {
    "pm.Agent": "enable_agent",
    "sa.Service": "enable_service",
    "sa.ServiceProfile": "enable_serviceprofile",
    "sa.ManagedObject": "enable_managedobject",
    "sa.ManagedObjectProfile": "enable_managedobjectprofile",
    "sa.AdministrativeDomain": "enable_administrativedomain",
    "sa.AuthProfile": "enable_authprofile",
    "sa.CommandSnippet": "enable_commandsnippet",
    "inv.AllocationGroup": "enable_allocationgroup",
    "inv.NetworkSegment": "enable_networksegment",
    "inv.Object": "enable_object",
    "inv.ObjectModel": "enable_objectmodel",
    "inv.Platform": "enable_platform",
    "inv.ResourceGroup": "enable_resourcegroup",
    "inv.Sensor": "enable_sensor",
    "inv.SensorProfile": "enable_sensorprofile",
    "inv.Interface": "enable_interface",
    "inv.FirmwarePolicy": "enable_firmwarepolicy",
    "crm.Subscriber": "enable_subscriber",
    "crm.SubscriberProfile": "enable_subscriber",
    "crm.Supplier": "enable_supplier",
    "crm.SupplierProfile": "enable_supplier",
    "dns.DNSZone": "enable_dnszone",
    "dns.DNSZoneRecord": "enable_dnszonerecord",
    "gis.Division": "enable_division",
    "kb.KBEntry": "enable_kbentry",
    "ip.Address": "enable_ipaddress",
    "ip.AddressProfile": "enable_addressprofile",
    "ip.AddressRange": "enable_ipaddressrange",
    "ip.Prefix": "enable_ipprefix",
    "ip.PrefixProfile": "enable_prefixprofile",
    "ip.VRF": "enable_vrf",
    "ip.VRFGroup": "enable_vrfgroup",
    "peer.AS": "enable_asn",
    "peer.ASSet": "enable_assetpeer",
    "peer.Peer": "enable_peer",
    "vc.VLAN": "enable_vlan",
    "vc.VLANProfile": "enable_vlanprofile",
    "vc.VPN": "enable_vpn",
    "vc.VPNProfile": "enable_vpnprofile",
    "sla.SLAProbe": "enable_slaprobe",
    "sla.SLAProfile": "enable_slaprofile",
    "fm.ActiveAlarm": "enable_alarm",
    "wf.State": "enable_workflowstate",
}

RESOURCE_MODELS = {"o": "inv.Object", "if": "inv.Interface", "si": "inv.SubInterface"}
