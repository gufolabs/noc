# ----------------------------------------------------------------------
# cfgsyslog datastream
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.datastream.base import DataStream
from noc.core.diagnostic.hub import SYSLOG_DIAG
from noc.models.label import Label
from noc.models.managedobject import ManagedObject
from noc.models.pool import Pool
from noc.models.remotesystem import RemoteSystem
from noc.models.state import State


class CfgSyslogDataStream(DataStream):
    name = "cfgsyslog"
    clean_id = DataStream.clean_id_int
    DIAGNOSTIC = SYSLOG_DIAG

    @classmethod
    def get_object(cls, id):
        mo = ManagedObject.objects.filter(id=id).values_list(
            "id",
            "name",
            "bi_id",
            "state",
            "pool",
            "fm_pool",
            "administrative_domain",
            "administrative_domain__name",
            "administrative_domain__remote_system",
            "administrative_domain__remote_id",
            "remote_system",
            "remote_id",
            "address",
            "labels",
            "effective_labels",
            "syslog_source_ip",
            "syslog_source_type",
            "event_processing_policy",
            "object_profile__event_processing_policy",
            "syslog_archive_policy",
            "object_profile__syslog_archive_policy",
        )[:1]
        if not mo:
            raise KeyError
        (
            mo_id,
            name,
            bi_id,
            state,
            pool,
            fm_pool,
            adm_domain,
            adm_domain_name,
            adm_domain_remote_system,
            adm_domain_remote_id,
            remote_system,
            remote_id,
            address,
            labels,
            effective_labels,
            syslog_source_ip,
            syslog_source_type,
            event_processing_policy,
            mop_event_processing_policy,
            syslog_archive_policy,
            mop_syslog_archive_policy,
        ) = mo[0]
        state = State.get_by_id(state)
        if state is None:
            raise KeyError
        # Check if object capable to receive syslog events
        if not state.is_enabled_interaction("EVENT") or str(syslog_source_type) == "d":
            msg = "Disabled by trap source ManagedObject"
            raise KeyError(msg)
        # Get effective event processing policy
        event_processing_policy = str(event_processing_policy)
        mop_event_processing_policy = str(mop_event_processing_policy)
        effective_epp = event_processing_policy == "E" or (
            event_processing_policy == "P" and mop_event_processing_policy == "E"
        )
        # Get effective event archiving policy
        syslog_archive_policy = str(syslog_archive_policy)
        mop_syslog_archive_policy = str(mop_syslog_archive_policy)
        effective_sap = syslog_archive_policy == "E" or (
            syslog_archive_policy == "P" and mop_syslog_archive_policy == "E"
        )
        # Check syslog events may be processed
        if not effective_epp and not effective_sap:
            msg = "No policy settings with Syslog"
            raise KeyError(msg)
        # Process syslog sources
        p = Pool.get_by_id(pool)
        if p is None:
            raise KeyError
        pool = str(p.name)
        fm_p = Pool.get_by_id(fm_pool) if fm_pool else None
        r = {
            "id": str(mo_id),
            "bi_id": bi_id,
            "pool": pool,
            "fm_pool": str(fm_p.name) if fm_p else pool,
            "addresses": [],
            "process_events": effective_epp,
            "archive_events": effective_sap,
            "managed_object": {
                "id": str(mo_id),
                "bi_id": str(bi_id),
                "name": name,
                "administrative_domain": {"id": adm_domain, "name": adm_domain_name},
                "labels": [
                    cls.qs(ll)
                    for ll in Label.objects.filter(
                        name__in=labels, expose_datastream=True
                    ).values_list("name")
                ],
            },
            "effective_labels": effective_labels,
            "name": name,
        }
        if remote_system:
            rs = RemoteSystem.get_by_id(remote_system)
            if rs is None:
                raise KeyError
            r["managed_object"]["remote_system"] = {"id": str(rs.id), "name": rs.name}
            r["managed_object"]["remote_id"] = remote_id
        if adm_domain_remote_system:
            rs = RemoteSystem.get_by_id(adm_domain_remote_system)
            if rs is None:
                raise KeyError
            r["managed_object"]["administrative_domain"]["remote_system"] = {
                "id": str(rs.id),
                "name": rs.name,
            }
            r["managed_object"]["administrative_domain"]["remote_id"] = adm_domain_remote_id
        if syslog_source_type == "m" and address:
            # Managed Object's address
            r["addresses"].append(str(address))
        elif syslog_source_type == "s" and syslog_source_ip:
            # Syslog source set manually
            r["addresses"] = [str(syslog_source_ip)]
        elif syslog_source_type == "l":
            # Loopback address
            r["addresses"] = cls._get_loopback_addresses(mo_id)
            if not r["addresses"]:
                msg = "No Loopback interface with address"
                raise KeyError(msg)
        elif syslog_source_type == "a":
            # All interface addresses
            r["addresses"] = cls._get_all_addresses(mo_id)
            if not r["addresses"]:
                msg = "No interfaces with IP"
                raise KeyError(msg)
        else:
            msg = f"Unsupported Trap Source Type: {syslog_source_type}"
            raise KeyError(msg)
        return r

    @classmethod
    def _get_loopback_addresses(cls, mo_id):
        # NOC modules
        from noc.models.interface import Interface
        from noc.models.subinterface import SubInterface

        # Get all loopbacks
        if_ids = [
            d["_id"]
            for d in Interface._get_collection().find(
                {"managed_object": int(mo_id), "type": "loopback"}, {"_id": 1}
            )
        ]
        if not if_ids:
            return []
        # Get loopback's addresses
        r = []
        for d in SubInterface._get_collection().find(
            {
                "managed_object": int(mo_id),
                "interface": {"$in": if_ids},
                "ipv4_addresses": {"$exists": True},
            },
            {"_id": 0, "ipv4_addresses": 1},
        ):
            r.extend(str(a).split("/")[0] for a in d.get("ipv4_addresses", []))
        return r

    @classmethod
    def _get_all_addresses(cls, mo_id):
        # NOC modules
        from noc.models.subinterface import SubInterface

        r = []
        for d in SubInterface._get_collection().find(
            {"managed_object": int(mo_id), "ipv4_addresses": {"$exists": True}}, {"ipv4_addresses"}
        ):
            r.extend(str(a).split("/")[0] for a in d.get("ipv4_addresses", []))
        return r

    @classmethod
    def get_meta(cls, data):
        return {"pool": data.get("pool")}

    @classmethod
    def filter_pool(cls, name):
        return {f"{cls.F_META}.pool": name}
