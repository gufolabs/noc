# ----------------------------------------------------------------------
# help command
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import argparse
import ast
import os
import subprocess
from pathlib import Path

# NOC modules
from noc.config import config
from noc.core.management.base import BaseCommand


class Command(BaseCommand):
    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        parser.add_argument("command", nargs=argparse.REMAINDER, help="Show command's help")

    def handle(self, command: list[str] | None = None, *args, **options) -> None:
        if command:
            self.help_command(command[0])
            return
        self.list_commands()

    def list_commands(self) -> None:
        def get_help_from_command(path: str) -> str:
            with Path(path).open() as f:
                tree = ast.parse(f.read())
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef) and node.name == "Command":
                    for attr in node.body:
                        if isinstance(attr, ast.Assign) and attr.targets[0].id == "help":
                            if isinstance(attr.value, ast.Constant):
                                return attr.value.value
            return ""

        commands = set()
        for root in config.get_customized_paths("commands"):
            prefix = "" if root == "commands" else "custom/"
            for p in Path(root).iterdir():
                if p.name.startswith("_") or p.name.startswith("."):
                    continue
                if p.name.endswith(".py"):
                    commands.add((prefix, p.name[:-3], get_help_from_command(str(p))))
        for cmd in sorted(commands):
            self.print(f"{cmd[0] + cmd[1]:20} {cmd[2]}")

    def help_command(self, cmd: str) -> None:
        for root in config.get_customized_paths("commands"):
            # Python, call help
            path = Path(root) / f"{cmd}.py"
            if path.exists():
                rc = subprocess.call([os.environ.get("NOC_CMD", "./noc"), cmd, "--help"])
                if rc:
                    self.die(f"Command help exited with code {rc}")
                return
        # Command not found
        self.die(f"Unknown command '{cmd}'")
