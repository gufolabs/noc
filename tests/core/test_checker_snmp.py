# ----------------------------------------------------------------------
# SNMP checker tests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.checkers.snmp import SNMPProtocolChecker
from noc.core.script.scheme import SNMPv3Credential


def test_get_snmpv3_user_auth_priv() -> None:
    cred = SNMPv3Credential(
        username="user",
        auth_key="auth",
        private_key="0123456789abcdef",
        private_proto="AES",
    )
    user = SNMPProtocolChecker.get_snmpv3_user(cred)
    assert user.auth_key is not None
    assert user.priv_key is not None


def test_get_snmpv3_user_auth_only() -> None:
    cred = SNMPv3Credential(username="user", auth_key="auth")
    user = SNMPProtocolChecker.get_snmpv3_user(cred)
    assert user.auth_key is not None
    assert user.priv_key is None


def test_get_snmpv3_user_priv_without_auth() -> None:
    # gufo-snmp User forbids priv without auth; the builder must fall
    # back to the noAuthNoPriv user instead of raising
    cred = SNMPv3Credential(username="user", private_key="0123456789abcdef", private_proto="AES")
    user = SNMPProtocolChecker.get_snmpv3_user(cred)
    assert user.auth_key is None
    assert user.priv_key is None
