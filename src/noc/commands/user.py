# ---------------------------------------------------------------------
# Maintain users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import argparse
import random

# NOC modules
from noc.aaa.models.permission import Permission
from noc.aaa.models.user import User
from noc.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Manage users"

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        subparsers = parser.add_subparsers(dest="cmd", required=True)
        # extract command
        user_create = subparsers.add_parser("add")
        (user_create.add_argument("--username", dest="username", action="store", help="User name"),)
        (user_create.add_argument("--email", dest="email", action="store", help="Email"),)
        (
            user_create.add_argument(
                "--template", dest="template", action="append", help="Apply template"
            ),
        )
        (
            user_create.add_argument(
                "--pwgen", dest="pwgen", action="store_true", help="Generate random password"
            ),
        )

    pwset = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890"
    PWLEN = 12

    TEMPLATES = {"probe": ["pm:probe:config"]}

    def out(self, msg) -> None:
        if not self.verbose_level:
            return
        self.print(msg)

    def handle(self, cmd: str, *args, **options) -> None:
        getattr(self, f"handle_{cmd}")(*args, **options)

    def handle_add(self, *args, **options) -> None:
        if "username" not in options:
            msg = "Username is not set"
            raise CommandError(msg)
        if "email" not in options:
            msg = "Email is not set"
            raise CommandError(msg)
        if "pwgen" in options:
            passwd = "".join(random.choice(self.pwset) for _ in range(self.PWLEN))
        else:
            passwd = None
        if not passwd:
            msg = "Password is not set"
            raise CommandError(msg)
        permissions = set()
        if not options.get("template"):
            msg = "template permission not set"
            raise CommandError(msg)
        for t in options["template"]:
            if t not in self.TEMPLATES:
                msg = f"Invalid template '{t}'"
                raise CommandError(msg)
            permissions.update(self.TEMPLATES[t])
        if not permissions:
            msg = "No permissions set"
            raise CommandError(msg)
        # Create user
        u = User(username=options["username"], email=options["email"], is_active=True)
        try:
            u.set_password(passwd, save=False)
        except ValueError as e:
            self.die(f"Cannot set password: {e.args[0]}")
        u.save()
        for p in permissions:
            try:
                perm = Permission.objects.get(name=p)
            except Permission.DoesNotExist:
                perm = Permission(name=p)
                perm.save()
            perm.users.add(u)
        self.print(passwd)
