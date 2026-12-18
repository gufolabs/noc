# ----------------------------------------------------------------------
# SNMP SET PDU generator
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import random

from .ber import BEREncoder
from .consts import PDU_SET_REQUEST
from .version import SNMP_v1, SNMP_v2c


def set_pdu(community, varbinds, request_id=None, version=SNMP_v2c):
    """
    Generate SNMP v2c SET PDU
    Args:
        varbinds: List of (oid, value)
    Returns:
        Result of generate snmp v2c set pdu.
    """
    if version not in (SNMP_v1, SNMP_v2c):
        msg = "Unsupported SNMP version"
        raise NotImplementedError(msg)
    e = BEREncoder()
    if not request_id:
        request_id = random.randint(0, 0x7FFFFFFF)
    # Encode variable bindings
    vbs = []
    for oid, value in varbinds:
        match value:
            case None:
                v = e.encode_null()
            case str():
                v = e.encode_octet_string(value)
            case int():
                v = e.encode_int(value)
            case _:
                msg = "Unknown varbind type"
                raise ValueError(msg)
        vbs.append(e.encode_sequence([e.encode_oid(oid), v]))
    varbinds = e.encode_sequence(vbs)
    # Encode RFC-1905 SNMP SET PDU
    pdu = e.encode_choice(
        PDU_SET_REQUEST,
        [
            e.encode_int(request_id),
            e.encode_int(0),  # Error status
            e.encode_int(0),  # Error index
            varbinds,
        ],
    )
    # SNMP v2c PDU
    return e.encode_sequence([e.encode_int(version), e.encode_octet_string(community), pdu])
