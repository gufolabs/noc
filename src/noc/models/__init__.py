# ---------------------------------------------------------------------
# NOC models registry
# ---------------------------------------------------------------------
# TESTS: ALLOW_NON_EMPTY_INIT
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------
"""
NOC models registry.

The registry is a Gufo Loader over the flat ``noc.models`` package
(one module, one model) plus the concrete models of the
``noc.models.partials`` subpackage. Every model self-declares its
identity via ``ModelIdMixin``; the ``model_id -> class`` mapping is
built lazily on first access.

The derived feature registries (``FTS_MODELS``,
``RESOURCE_MODELS``) are resolved lazily as well (PEP 562).
"""

# Python modules
import importlib
import logging
from collections.abc import Iterable
from typing import TYPE_CHECKING, Any, cast

# Third-party modules
from bson import ObjectId
from django.db.models import Model as DjangoModel
from mongoengine.document import Document

# NOC modules
from noc.config import config
from noc.core.model.base import NOCModel
from noc.core.model.loaders.base import FeatureModelLoader, ModelLoader
from noc.core.model.mixins.fts import FTSMixin
from noc.core.model.mixins.resource import ResourceMixin

if TYPE_CHECKING:
    # NOC modules
    from noc.core.model.mixins.model_id.base import ModelIdMixin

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


# The ClickHouse dashboard models still live in noc.bi.models until
# the CH-models migration stage; they are merged into the registry
# from this static map
_EXTRA_MODELS: dict[str, str] = {
    "bi.Dashboard": "noc.bi.models.dashboard.Dashboard",
    "bi.DashboardLayout": "noc.bi.models.dashboardlayout.DashboardLayout",
}

# Flat model package (per-stem custom shadowing, same convention as
# migrations) plus the concrete partial models
_MODEL_BASES = [
    *config.iter_customized_bases("noc.models", prefer_custom=True),
    "noc.models.partials",
]

# Model file name -> model id for the classes whose ``cls.lower()``
# name is a Python keyword
_STEM_EXCEPTIONS: dict[str, str] = {
    "peer.AS": "asn",
}

model_loader: ModelLoader = ModelLoader(bases=_MODEL_BASES)
fts_loader: FeatureModelLoader = FeatureModelLoader(FTSMixin, bases=_MODEL_BASES)
resource_loader: FeatureModelLoader = FeatureModelLoader(ResourceMixin, bases=_MODEL_BASES)

# Model registry cache: model_id -> class
_MODELS_BY_ID: dict[str, DB_MODEL_TYPE] | None = None


def _resolve_extra(model_id: str) -> DB_MODEL_TYPE:
    """Resolve a static extra registry entry (module path)."""
    mod_name, cls_name = _EXTRA_MODELS[model_id].rsplit(".", 1)
    return getattr(importlib.import_module(mod_name), cls_name)


def models_by_id() -> dict[str, DB_MODEL_TYPE]:
    """
    Return the model_id -> class registry, building it on first call.

    Returns:
        Dict of model_id -> model class.
    """
    global _MODELS_BY_ID
    if _MODELS_BY_ID is None:
        registry: dict[str, DB_MODEL_TYPE] = {
            cast("type[ModelIdMixin]", model).get_model_id(): cast("DB_MODEL_TYPE", model)
            for model in model_loader.values()
        }
        for model_id in _EXTRA_MODELS:
            registry[model_id] = _resolve_extra(model_id)
        _MODELS_BY_ID = registry
    registry = _MODELS_BY_ID
    assert registry is not None
    return registry


def get_model(model_id: str) -> DB_MODEL_TYPE:
    """
    Return the model/document class for the given model id.

    Args:
        model_id: Model identifier.

    Returns:
        Model or document class.

    Raises:
        AssertionError: If the model id is unknown.
    """
    model = models_by_id().get(model_id)
    if model is None:
        msg = f"Invalid model id: {model_id}"
        raise AssertionError(msg)
    return model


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
    """Force-build the model registry."""
    models_by_id()


def iter_model_id() -> Iterable[str]:
    """
    Iterate all model ids.
    """
    yield from models_by_id()


def __getattr__(name: str) -> Any:
    """
    Lazily resolve the derived feature registries (PEP 562).

    Args:
        name: Attribute name.

    Returns:
        The derived registry.

    Raises:
        AttributeError: If the attribute is unknown.
    """
    if name == "FTS_MODELS":
        return [cast("type[ModelIdMixin]", model).get_model_id() for model in fts_loader.values()]
    if name == "RESOURCE_MODELS":
        registry: dict[str, str] = {}
        for model in resource_loader.values():
            prefix = cast("type[ResourceMixin]", model).resource_prefix
            if prefix is not None:
                registry[prefix] = cast("type[ModelIdMixin]", model).get_model_id()
        return registry
    msg = f"module {__name__!r} has no attribute {name!r}"
    raise AttributeError(msg)


# Model -> label enable setting. A literal (not derived): it also
# covers the four label models without LabelMixin (ActiveAlarm,
# NetworkSegment, ObjectModel, SLAProfile), whose settings carry
# pre-existing semantics (see the test_0010_label_mixin contract)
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
