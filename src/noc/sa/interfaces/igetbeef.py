# ----------------------------------------------------------------------
# IGetBeefInterface
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Annotated, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import defaults

from .base import DictListParameter, DictParameter, IntParameter, StringParameter
from .types import OID


class MibEncoding(StrEnum):
    """MIB text encodings (IGetBeef)"""

    HEX = "hex"
    BASE64 = "base64"


class CliEncoding(StrEnum):
    """CLI text encodings (IGetBeef)"""

    QUOPRI = "quopri"


Q_TYPES = [
    "str",  # Arbitrary string answer
    "int",  # Arbitrary integer answer
    "bool",  # Arbitrary boolean parameter
    "cli",  # CLI command, should be executed
    "snmp-get",  # Single SNMP get
    "snmp-getnext",  # Getnext/bulk
]


class GetBeefBox(TypedDict):
    profile: Required[str]
    vendor: Required[str]
    platform: Required[str]
    version: Required[str]


class GetBeefCliFsm(TypedDict):
    state: Required[str]
    reply: Required[list[str]]


class GetBeefCli(TypedDict):
    names: Required[list[str]]
    request: Required[str]
    reply: Required[list[str]]


class GetBeefMib(TypedDict):
    oid: Required[OID]
    value: Required[str]


class GetBeef(TypedDict, total=False):
    version: Required[Annotated[str, defaults(version="1")]]
    uuid: Required[str]
    spec: Required[str]
    box: Required[GetBeefBox]
    changed: Required[str]
    description: NotRequired[str]
    cli_fsm: Required[list[GetBeefCliFsm]]
    cli: Required[list[GetBeefCli]]
    mib: Required[list[GetBeefMib]]
    mib_encoding: Required[Annotated[MibEncoding, defaults(mib_encoding="hex")]]
    cli_encoding: Required[Annotated[CliEncoding, defaults(cli_encoding="quopri")]]


class IGetBeef(BaseInterface):
    # Input spec
    spec = DictParameter(
        attrs={
            # Spec format version
            "version": StringParameter(default="1"),
            # @todo: Replace with UUID parameter
            "uuid": StringParameter(),
            "revision": IntParameter(default=1, required=False),
            "profile": StringParameter(),
            "author": StringParameter(),
            # @todo: Replace with UUID
            "quiz": StringParameter(),
            "answers": DictListParameter(
                attrs={
                    "name": StringParameter(),
                    "type": StringParameter(choices=Q_TYPES),
                    # Command for type == cli
                    # OID for type == snmp-get, snmp-getnext
                    "value": StringParameter(),
                    # Arbitrary comment from expert
                    "comment": StringParameter(required=False),
                }
            ),
        }
    )
    # Returned beef
    returns = GetBeef
