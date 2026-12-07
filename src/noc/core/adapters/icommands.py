# ---------------------------------------------------------------------
# Interface to execute series of commands and return a list of results
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated, Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import BooleanParameter, StringListParameter
from noc.core.interface.schema import defaults
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class CommandsDetails(TypedDict, total=False):
    """Result of a single command in the batch.

    Attributes:
        command: the command text
        skipped: command was skipped (not executed)
        error: error message (if any)
        code: error code (if any)
    """

    command: Required[str]
    skipped: Required[Annotated[bool, defaults(skipped=False)]]
    error: NotRequired[str]
    code: NotRequired[str]


class Commands(TypedDict):
    """Script result: batch command execution.

    Attributes:
        errors: at least one command failed
        output: list of command outputs
        details: per-command results
    """

    errors: Required[Annotated[bool, defaults(errors=False)]]
    output: Required[list[str]]
    details: Required[list[CommandsDetails]]


class ICommands(BaseInterface):
    """Batch CLI command execution."""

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


class BaseCommands[Q: BaseProfile = BaseProfile](BaseScript[Commands, Q]):
    """Execute a batch of CLI commands on a device.

    Result contains the overall error flag, per-command output
    and per-command details (skipped/error/code).
    """

    def execute(
        self,
        *,
        commands: list[str],
        ignore_cli_errors: bool | None = None,
        include_commands: bool | None = None,
        config_mode: bool | None = None,
        dry_run: bool | None = None,
        **kwargs: Any,
    ) -> Commands:
        return super().execute(
            commands=commands,
            ignore_cli_errors=ignore_cli_errors,
            include_commands=include_commands,
            config_mode=config_mode,
            dry_run=dry_run,
            **kwargs,
        )

    interface = ICommands
