# ----------------------------------------------------------------------
# Credentials
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from collections.abc import Iterable
from dataclasses import dataclass

# NOC modules
from noc.core.script.scheme import (
    CLICredential,
    SNMPCredential,
    SNMPv3Credential,
)
from noc.core.script.scheme import (
    Protocol as CredProtocol,
)


@dataclass(frozen=True)
class Credentials:
    user: str | None = None
    password: str | None = None
    super_password: str | None = None
    snmp_ro: str | None = None
    snmp_rw: str | None = None
    snmp_security_level: str | None = None
    snmp_username: str | None = None
    snmp_ctx_name: str | None = None
    snmp_auth_key: str | None = None
    snmp_auth_proto: str | None = None
    snmp_priv_key: str | None = None
    snmp_priv_proto: str | None = None
    snmp_rate_limit: int | None = None

    def get_snmp_credential(self) -> SNMPCredential | SNMPv3Credential | None:
        if self.snmp_security_level == "Community" and self.snmp_ro:
            return SNMPCredential(snmp_ro=self.snmp_ro, snmp_rw=self.snmp_rw)
        if self.snmp_security_level != "Community" and self.snmp_username:
            return SNMPv3Credential(
                username=self.snmp_username,
                auth_proto=self.snmp_auth_proto,
                auth_key=self.snmp_auth_key,
                private_proto=self.snmp_priv_proto,
                private_key=self.snmp_priv_key,
            )
        return None

    def get_cli_credential(
        self,
        protocol: CredProtocol | None = None,
        raise_privilege: bool = True,
    ) -> CLICredential | None:
        if not self.user:
            return None
        if protocol:
            return CLICredential(
                username=self.user,
                password=self.password,
                super_password=self.super_password,
                raise_privilege=raise_privilege,
                enable_protocols=(protocol.value,),
            )
        return CLICredential(
            username=self.user,
            password=self.password,
            super_password=self.super_password,
            raise_privilege=raise_privilege,
        )

    def __eq__(self, other):
        """Compare credential"""
        match other:
            case SNMPCredential():
                return self.get_snmp_credential() == other
            case SNMPv3Credential():
                return self.get_snmp_credential() == other
            case CLICredential():
                return self.get_cli_credential() == other
            case _:
                return super().__eq__(other)

    def update_credential(
        self,
        credential: SNMPCredential | SNMPv3Credential | CLICredential,
    ):
        """Update Credential"""
        match credential:
            case SNMPCredential():
                return Credentials(
                    snmp_security_level="Community",
                    snmp_ro=credential.snmp_ro,
                    snmp_rw=credential.snmp_rw,
                    snmp_username=self.snmp_username,
                    snmp_auth_proto=self.snmp_auth_proto,
                    snmp_auth_key=self.snmp_auth_key,
                    snmp_priv_proto=self.snmp_priv_proto,
                    snmp_priv_key=self.snmp_priv_key,
                    snmp_ctx_name=self.snmp_ctx_name,
                    snmp_rate_limit=self.snmp_rate_limit,
                    user=self.user,
                    password=self.password,
                    super_password=self.super_password,
                )
                # snmp_v1_only
            case SNMPv3Credential():
                return Credentials(
                    snmp_ro=self.snmp_ro,
                    snmp_rw=self.snmp_rw,
                    snmp_security_level=credential.security_level,
                    snmp_username=credential.username,
                    snmp_auth_proto=credential.auth_proto,
                    snmp_auth_key=credential.auth_key,
                    snmp_priv_proto=credential.private_proto,
                    snmp_priv_key=credential.private_key,
                    snmp_ctx_name=self.snmp_ctx_name,
                    snmp_rate_limit=self.snmp_rate_limit,
                    user=self.user,
                    password=self.password,
                    super_password=self.super_password,
                )
            case CLICredential():
                return Credentials(
                    snmp_ro=self.snmp_ro,
                    snmp_rw=self.snmp_rw,
                    snmp_security_level=self.snmp_security_level,
                    snmp_username=self.snmp_username,
                    snmp_auth_proto=self.snmp_auth_proto,
                    snmp_auth_key=self.snmp_auth_key,
                    snmp_priv_proto=self.snmp_priv_proto,
                    snmp_priv_key=self.snmp_priv_key,
                    snmp_ctx_name=self.snmp_ctx_name,
                    snmp_rate_limit=self.snmp_rate_limit,
                    user=credential.user,
                    password=credential.password,
                    super_password=credential.super_password,
                )
            case _:
                msg = "Unknown Credential"
                raise ValueError(msg)

    def iter_credential(
        self,
        cli_only: bool = False,
        snmp_only: bool = False,
    ) -> Iterable[tuple[str, str]]:
        """Iterate over credentail"""
        # CLI
        if not snmp_only or cli_only:
            for f, v in [
                ("user", self.user),
                ("password", self.password),
                ("super_password", self.super_password),
            ]:
                yield f, v
        if cli_only:
            return
        # SNMP
        for f, v in [("snmp_ro", self.snmp_ro), ("snmp_rw", self.snmp_rw)]:
            yield f, v
        # SNMPv3
        for f, v in [
            ("snmp_username", self.snmp_username),
            ("snmp_auth_proto", self.snmp_auth_proto),
            ("snmp_auth_key", self.snmp_auth_key),
            ("snmp_priv_proto", self.snmp_priv_proto),
            ("snmp_priv_key", self.snmp_priv_key),
        ]:
            yield f, v
