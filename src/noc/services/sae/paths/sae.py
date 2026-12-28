# ---------------------------------------------------------------------
# SAE API
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from fastapi import APIRouter

# NOC modules
from noc.config import config
from noc.core.cache.decorator import cachedmethod
from noc.core.dcs.base import ResolutionError
from noc.core.perf import metrics
from noc.core.script.loader import loader
from noc.core.script.scheme import BEEF, CLI_PROTOCOLS, HTTP_PROTOCOLS, PROTOCOLS
from noc.core.service.jsonrpcapi import JSONRPCAPI, APIError, api
from noc.core.wf.interaction import Interaction
from noc.models.capability import Capability
from noc.models.extstorage import ExtStorage
from noc.models.firmware import Firmware
from noc.models.managedobject import (
    CREDENTIAL_CACHE_VERSION,
    ManagedObject,
)  # Do not delete
from noc.models.platform import Platform
from noc.models.profile import Profile
from noc.models.state import State
from noc.models.template import Template
from noc.models.vendor import Vendor

# Increase whenever new field added or removed
CREDENTIALS_CACHE_VERSION = 3

router = APIRouter()


class SAEAPI(JSONRPCAPI):
    """
    SAE API
    """

    api_name = "api_sae"
    api_description = "Service SAE API"
    openapi_tags = ["JSON-RPC API"]
    url_path = "/api/sae"
    auth_required = False

    RUN_SQL = """
        SELECT
            mo.name, mo.profile,
            mo.vendor, mo.platform, mo.version,
            mo.scheme, mo.address, mo.port,
            mo."user", mo.password, mo.super_password, mo.remote_path,
            mo.snmp_ro, mo.pool, mo.software_image,
            mo.auth_profile_id,
            ap.user, ap.password, ap.super_password,
            ap.snmp_ro, ap.snmp_rw, ap.preferred_profile_credential,
            mo.cli_privilege_policy, mo.snmp_rate_limit,
            mop.cli_privilege_policy, mop.snmp_rate_limit,
            mo.access_preference, mop.access_preference,
            mop.beef_storage, mop.beef_path_template_id,
            mo.caps, mo.diagnostics, mo.state, mo.controller_id,
            mo.snmp_security_level, mo.snmp_username, mo.snmp_auth_proto,
            mo.snmp_auth_key, mo.snmp_priv_proto, mo.snmp_priv_key,
            mo.snmp_ctx_name,
            ap.snmp_security_level, ap.snmp_username, ap.snmp_auth_proto,
            ap.snmp_auth_key, ap.snmp_priv_proto, ap.snmp_priv_key,
            ap.snmp_ctx_name
        FROM
            managedobject mo
            JOIN managedobjectprofile mop ON (mo.object_profile_id = mop.id)
            LEFT JOIN authprofile ap ON (mo.auth_profile_id = ap.id)
        WHERE mo.id = %s
    """

    async def resolve_activator(self, pool):
        sn = f"activator-{pool}"
        for i in range(config.sae.activator_resolution_retries):
            try:
                return await self.service.dcs.resolve(
                    sn, timeout=config.sae.activator_resolution_timeout
                )
            except ResolutionError as e:
                self.logger.info("Cannot resolve %s: %s", sn, e)
                metrics["error", ("type", "resolve_activator")] += 1
        return None

    async def get_activator_url(self, pool) -> str | None:
        svc = await self.resolve_activator(pool)
        if svc:
            return f"http://{svc}/api/activator/"
        metrics["error", ("type", "empty_activator_list_response")] += 1
        return None

    @api
    async def script(
        self,
        object_id,
        script,
        args=None,
        timeout=None,  # noqa: ASYNC109  # NBI API param, forwarded to activator
        streaming=None,
        return_metrics: bool = False,
    ):
        """
        Execute SA script against ManagedObject
        Args:
            object_id: Managed Object id
            script: Script name (Either with or without profile)
            args: Dict with input arguments
            timeout: Script timeout in seconds
            streaming: Send script result to stream
            return_metrics: Return execution metrics with result
        """
        # Resolve object data
        data = self.get_object_data(object_id)
        # Find pool name
        pool = self.service.get_pool_name(data["pool_id"])
        if not pool:
            metrics["error", ("type", "pool_not_found")] += 1
            msg = "Pool not found"
            raise APIError(msg)
        # Check script is exists
        script_name = f"{data['profile']}.{script}"
        if not loader.has_script(script_name):
            metrics["error", ("type", "invalid_scripts_request")] += 1
            msg = "Invalid script"
            raise APIError(msg)
        url = await self.get_activator_url(pool)
        if not url:
            msg = f"No active activators for pool '{pool}'"
            raise APIError(msg)
        return self.redirect(
            url,
            "script",
            [
                script_name,
                data["credentials"],
                data["capabilities"],
                data["version"],
                args,
                timeout,
                None,  # session
                None,  # session_timeout
                streaming,
                return_metrics,
                data["controller"],
            ],
        )

    @api
    async def get_credentials(self, object_id):
        # Resolve object data
        data = self.get_object_data(object_id)
        # Find pool name
        pool = self.service.get_pool_name(data["pool_id"])
        if not pool:
            metrics["error", ("type", "pool_not_found")] += 1
            msg = "Pool not found"
            raise APIError(msg)
        data["pool"] = pool
        return data

    @cachedmethod(key="cred-%s", version=CREDENTIAL_CACHE_VERSION)
    def get_object_data(self, object_id):
        """
        Worker to resolve credentials
        """
        object_id = int(object_id)
        # Get Object's attributes
        with self.service.get_pg_connect() as connection:
            cursor = connection.cursor()
            cursor.execute(self.RUN_SQL, [object_id])
            data = cursor.fetchall()
        if not data:
            metrics["error", ("type", "object_not_found")] += 1
            msg = "Object is not found"
            raise APIError(msg)
        # Get object credentials
        (
            name,
            profile,
            vendor,
            platform,
            version,
            scheme,
            address,
            port,
            user,
            password,
            super_password,
            remote_path,
            snmp_ro,
            pool_id,
            sw_image,
            auth_profile_id,
            ap_user,
            ap_password,
            ap_super_password,
            ap_snmp_ro,
            ap_snmp_rw,
            ap_preferred_profile_credential,
            privilege_policy,
            o_snmp_rate_limit,
            p_privilege_policy,
            p_snmp_rate_limit,
            o_access_preference,
            p_access_preference,
            beef_storage_id,
            beef_path_template_id,
            caps,
            _diagnostics,
            state,
            controller,
            snmp_security_level,
            snmp_username,
            snmp_auth_proto,
            snmp_auth_key,
            snmp_priv_proto,
            snmp_priv_key,
            snmp_ctx_name,
            ap_snmp_security_level,
            ap_snmp_username,
            ap_snmp_auth_proto,
            ap_snmp_auth_key,
            ap_snmp_priv_proto,
            ap_snmp_priv_key,
            ap_snmp_ctx_name,
        ) = data[0]
        # Check object is managed
        state = State.get_by_id(state)
        if state is None or not state.is_enabled_interaction(Interaction.ServiceActivation):
            metrics["error", ("type", "object_not_managed")] += 1
            msg = "Object is not managed"
            raise APIError(msg)
        # Build capabilities
        capabilities = {}
        if caps:
            for c in caps:
                cc = Capability.get_by_id(c["capability"])
                if cc:
                    capabilities[cc.name] = c.get("value")
        if auth_profile_id and ap_preferred_profile_credential:
            user = ap_user
            password = ap_password
            super_password = ap_super_password
            snmp_ro = ap_snmp_ro
            snmp_rw = ap_snmp_rw  # noqa: F841
            snmp_security_level = ap_snmp_security_level
            snmp_username = ap_snmp_username
            snmp_auth_proto = ap_snmp_auth_proto
            snmp_auth_key = ap_snmp_auth_key
            snmp_priv_proto = ap_snmp_priv_proto
            snmp_priv_key = ap_snmp_priv_key
            snmp_ctx_name = ap_snmp_ctx_name
        if privilege_policy == "E":
            raise_privileges = True
        elif privilege_policy == "P":
            raise_privileges = p_privilege_policy == "E"
        else:
            raise_privileges = False
        access_preference = o_access_preference
        if o_access_preference == "P":
            access_preference = p_access_preference
        snmp_rate_limit = o_snmp_rate_limit
        if not o_snmp_rate_limit:
            snmp_rate_limit = p_snmp_rate_limit
        # Build credentials
        credentials = {
            "name": name,
            "address": address,
            "user": user,
            "password": password,
            "super_password": super_password,
            "path": remote_path,
            "raise_privileges": raise_privileges,
            "access_preference": access_preference,
            "snmp_rate_limit": snmp_rate_limit,
        }
        if snmp_ro and snmp_security_level == "Community":
            credentials["snmp_ro"] = snmp_ro
            if capabilities.get("SNMP | v2c"):
                credentials["snmp_version"] = "v2c"
            elif capabilities.get("SNMP | v1"):
                credentials["snmp_version"] = "v1"
        # Bild security level SNMPv3
        if snmp_username and snmp_security_level != "Community":
            if capabilities.get("SNMP | v3"):
                credentials["snmp_version"] = "v3"
            credentials["snmp_username"] = snmp_username
            credentials["snmp_ctx_name"] = snmp_ctx_name
            if snmp_security_level == "authNoPriv":
                credentials["snmp_auth_proto"] = snmp_auth_proto
                credentials["snmp_auth_key"] = snmp_auth_key
            elif snmp_security_level == "authPriv":
                credentials["snmp_auth_proto"] = snmp_auth_proto
                credentials["snmp_auth_key"] = snmp_auth_key
                credentials["snmp_priv_proto"] = snmp_priv_proto
                credentials["snmp_priv_key"] = snmp_priv_key
        if scheme in CLI_PROTOCOLS:
            credentials["cli_protocol"] = PROTOCOLS[scheme]
            if port:
                credentials["cli_port"] = port
        elif scheme in HTTP_PROTOCOLS:
            credentials["http_protocol"] = PROTOCOLS[scheme]
            if port:
                credentials["http_port"] = port
        # Build version
        if vendor and platform and version:
            vendor = Vendor.get_by_id(vendor)
            platform_model = Platform.get_by_id(platform)
            firmware = Firmware.get_by_id(version)
            if vendor is None or platform_model is None or firmware is None:
                version = None
            else:
                version = {
                    "vendor": vendor.code[0] if vendor.code else vendor.name,
                    "platform": platform_model.name,
                    "version": firmware.version,
                }
                if sw_image:
                    version["image"] = sw_image
                # Apply firmware policy discovery settings
                fws = firmware.get_effective_object_settings()
                if o_access_preference == "P" and "access_preference" in fws:
                    credentials["access_preference"] = fws["access_preference"]
                if o_access_preference == "P" and "snmp_rate_limit" in fws:
                    credentials["snmp_rate_limit"] = fws["snmp_rate_limit"]
        else:
            version = None
        # Beef processing
        if scheme == BEEF and beef_storage_id and beef_path_template_id:
            mo = ManagedObject.get_by_id(object_id)
            tpl = Template.get_by_id(beef_path_template_id)
            if tpl is None:
                msg = f"Template {beef_path_template_id} not found"
                raise APIError(msg)
            beef_path = tpl.render_subject(object=mo)
            if beef_path:
                storage = ExtStorage.get_by_id(beef_storage_id)
                if storage is None:
                    msg = f"ExtStorage {beef_storage_id} not found"
                    raise APIError(msg)
                credentials["beef_storage_url"] = storage.url
                credentials["beef_path"] = beef_path
        # Controller processing
        if controller and "Controller | LocalId" in capabilities:
            c = ManagedObject.get_by_id(controller)
            if c is None:
                msg = f"ManagedObject {controller} not found"
                raise APIError(msg)
            controller = {
                "local_id": capabilities["Controller | LocalId"],
                "global_id": capabilities.get("Controller | GlobalId"),
                "address": c.address,
                "port": c.port,
                "user": c.credentials.user,
                "password": c.credentials.password,
            }
        else:
            controller = None
        profile_obj = Profile.get_by_id(profile)
        if profile_obj is None:
            msg = f"Profile {profile} not found"
            raise APIError(msg)
        return {
            "profile": profile_obj.name,
            "pool_id": pool_id,
            "credentials": credentials,
            "capabilities": capabilities,
            "version": version,
            "controller": controller,
        }


# Install endpoints
SAEAPI(router)
