# ---------------------------------------------------------------------
# Interface to execute series of commands and return a list of results
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import defaults

from .base import BooleanParameter, StringListParameter


class CommandsDetails(TypedDict, total=False):
    command: Required[str]
    skipped: Required[Annotated[bool, defaults(skipped=False)]]
    error: NotRequired[str]
    code: NotRequired[str]


class Commands(TypedDict):
    errors: Required[Annotated[bool, defaults(errors=False)]]
    output: Required[list[str]]
    details: Required[list[CommandsDetails]]


class ICommands(BaseInterface):
    # List of commands
    commands = StringListParameter()
    # Do not stop on CLI errors
    ignore_cli_errors = BooleanParameter(default=False)
    # Return executed commands
    include_commands = BooleanParameter(default=False)
    # Execute command on Device Config Mode
    config_mode = BooleanParameter(default=False)
    # Execute without execute on CLI
    dry_run = BooleanParameter(default=False)
    returns = Commands
