# ----------------------------------------------------------------------
# IGetBeefInterface
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Annotated, Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import (
    DictListParameter,
    DictParameter,
    IntParameter,
    StringParameter,
)
from noc.core.interface.schema import defaults
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import OID


class MibEncoding(StrEnum):
    """MIB text encodings (IGetBeef).

    Attributes:
        HEX: hex encoding
        BASE64: base64 encoding
    """

    HEX = "hex"
    BASE64 = "base64"


class CliEncoding(StrEnum):
    """CLI text encodings (IGetBeef).

    Attributes:
        QUOPRI: quoted-printable encoding
    """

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
    """Managed object snapshot in the beef package.

    Attributes:
        profile: object profile name
        vendor: vendor name
        platform: platform name
        version: software version
    """

    profile: Required[str]
    vendor: Required[str]
    platform: Required[str]
    version: Required[str]


class GetBeefCliFsm(TypedDict):
    """CLI FSM (state machine) exchange record.

    Attributes:
        state: FSM state name
        reply: lines of the device reply in this state
    """

    state: Required[str]
    reply: Required[list[str]]


class GetBeefCli(TypedDict):
    """CLI command and reply record.

    Attributes:
        names: list of quiz question names answered by this reply
        request: CLI command
        reply: lines of the device reply
    """

    names: Required[list[str]]
    request: Required[str]
    reply: Required[list[str]]


class GetBeefMib(TypedDict):
    """MIB variable and value record.

    Attributes:
        oid: SNMP OID
        value: variable value (encoding defined by mib_encoding)
    """

    oid: Required[OID]
    value: Required[str]


class GetBeef(TypedDict, total=False):
    """Beef package: expert debug/quiz data for a managed object.

    Attributes:
        version: spec format version
        uuid: package UUID
        spec: quiz spec (questions)
        box: managed object snapshot
        changed: revision timestamp
        description: package description
        cli_fsm: CLI FSM exchange records
        cli: CLI command/reply records
        mib: MIB variable/value records
        mib_encoding: encoding of MIB values (MibEncoding)
        cli_encoding: encoding of CLI text (CliEncoding)
    """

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
    """BEEF (browser exploitation framework) attack state."""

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


class BaseGetBeef[Q: BaseProfile = BaseProfile](BaseScript[GetBeef, Q]):
    """Get beef package: expert debug/quiz data for a managed object.

    Collects a box snapshot, CLI command replies and MIB values
    in a single transferable package for expert analysis.
    """

    def execute(self, *, spec: dict[str, Any], **kwargs: Any) -> GetBeef:
        return super().execute(spec=spec, **kwargs)

    interface = IGetBeef
