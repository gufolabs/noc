# ---------------------------------------------------------------------
# ./noc prefix-list
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import argparse
from pathlib import Path

# NOC modules
from noc.core.management.base import BaseCommand, CommandError
from noc.core.mongo.connection import connect
from noc.peer.models.whoiscache import WhoisCache
from noc.sa.models.profile import Profile


class Command(BaseCommand):
    help = "CLI Prefix-list builder"

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        (
            parser.add_argument(
                "--output",
                "-o",
                dest="output",
                action="store",
                default="/dev/stdout",
                help="Write output to file",
            ),
        )
        (
            parser.add_argument(
                "--profile", "-p", dest="profile", action="store", help="Device profile"
            ),
        )
        parser.add_argument(
            "--name", "-n", dest="name", action="store", default="pl", help="prefix-list name"
        )
        parser.add_argument("args", nargs=1)

    def handle(self, *args, **options) -> None:
        # Check expression
        if len(args) != 1:
            msg = "No expression given"
            raise CommandError(msg)
        connect()
        expression = args[0]
        # Process profile
        profile = None
        if options["profile"]:
            profile = Profile.get_by_name(options["profile"])
            if not profile:
                msg = f"Invalid profile: {options['profile']}"
                raise CommandError(msg)
        # Create output
        try:
            out = Path(options["output"]).open("w")
        except OSError as e:
            raise CommandError(str(e)) from e
        # Build
        self.build_prefix_list(out, expression, options["name"], profile)
        # Finalize
        out.close()

    def build_prefix_list(self, out, expression, name, profile) -> None:
        if not WhoisCache.has_asset_members():
            self.die("AS-SET members cache is empty. Please update Whois Cache")
        if not WhoisCache.has_origin_routes():
            self.die("Origin routes cache is empty. Please update Whois Cache")
        if not WhoisCache.has_asset(expression):
            self.die("Unknown AS-SET")
        prefixes = WhoisCache.resolve_as_set_prefixes_maxlen(expression)
        if profile is None:
            ll = "\n".join(p[0] for p in prefixes)
        else:
            ll = profile.get_profile().generate_prefix_list(name, prefixes)
        if not ll.endswith("\n"):
            ll += "\n"
        out.write(ll)
