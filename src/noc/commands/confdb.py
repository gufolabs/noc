# ----------------------------------------------------------------------
# ./noc confdb
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import argparse
from pathlib import Path

# NOC modules
from noc.config import config
from noc.core.management.base import BaseCommand
from noc.core.mongo.connection import connect
from noc.core.profile.loader import loader
from noc.core.profile.names import mangle_profile_name
from noc.core.text import format_table


class Command(BaseCommand):
    PREFIX = config.path.cp_new

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        subparsers = parser.add_subparsers(dest="cmd", required=True)
        # syntax command
        syntax_parser = subparsers.add_parser("syntax")
        syntax_parser.add_argument("--profile", help="Profile Name")
        syntax_parser.add_argument("path", nargs=argparse.REMAINDER)
        # tokenizer command
        tokenizer_parser = subparsers.add_parser("tokenizer")
        tokenizer_parser.add_argument("--object", help="Managed Object ID")
        tokenizer_parser.add_argument("--profile", help="Profile Name")
        tokenizer_parser.add_argument("--config", help="Config Path")
        # config command
        normalizer_parser = subparsers.add_parser("normalizer")
        normalizer_parser.add_argument("--object", help="Managed Object ID")
        normalizer_parser.add_argument("--profile", help="Profile Name")
        normalizer_parser.add_argument("--config", help="Config Path")
        normalizer_parser.add_argument("--errors-policy", help="Errors Policy")
        # query command
        query_parser = subparsers.add_parser("query")
        query_parser.add_argument("--object", help="Managed Object ID")
        query_parser.add_argument("--profile", help="Profile Name")
        query_parser.add_argument("--config", help="Config Path")
        query_parser.add_argument("query", help="Query request")
        # query command
        dump_parser = subparsers.add_parser("dump")
        dump_parser.add_argument(
            "--show-hints", action="store_true", help="Disable cleanup hints section"
        )
        dump_parser.add_argument("--object", help="Managed Object ID")

    def handle(self, cmd: str, *args, **options) -> None:
        getattr(self, f"handle_{cmd}")(*args, **options)

    def handle_syntax(
        self, path: list[str] | None = None, profile: str | None = None, *args, **kwargs
    ) -> None:
        def dump_node(node, level: int = 0, recursive: bool = True) -> None:
            indent = "  " * level
            if node.name:
                label = f"<{node.name}>"
            elif node.token is None:
                label = "ANY"
            else:
                label = node.token
            if node.multi:
                label = f"*{label}"
            self.print(f"{indent}{label}")
            if recursive and node.children:
                for nc in node.children:
                    dump_node(nc, level + 1)

        def find_root(children, rest_path, level: int = 0):
            if not rest_path:
                return children
            if len(children) == 1 and not children[0].token:
                dump_node(children[0], level, recursive=False)
                return find_root(children[0].children, rest_path[1:], level=level + 1)
            p = rest_path[0]
            for cc in children:
                if cc.token == p:
                    dump_node(cc, level, recursive=False)
                    return find_root(cc.children, rest_path[1:], level=level + 1)

        # NOC modules
        from noc.core.confdb.syntax.base import SYNTAX
        from noc.core.handler import get_handler

        s = SYNTAX
        if profile:
            p = loader.get_profile(profile)
            if not p:
                self.die(f"Invalid profile: {profile}")
            n_handler, _n_config = p.get_config_normalizer(self)
            n_cls = get_handler(
                f"noc.adapters.{mangle_profile_name(p.name)}.confdb.normalizer.{n_handler}"
            )
            s = n_cls.SYNTAX
        root = find_root(s, path)
        if not root:
            return
        for c in root:
            dump_node(c, level=len(path) if path else 0)

    def handle_tokenizer(
        self,
        object: str | None = None,
        profile: str | None = None,
        config: str | None = None,
        *args,
        **kwargs,
    ) -> None:
        cfg = None
        if config:
            if not Path(config).exists():
                self.die(f"File not found: {config}")
            with Path(config).open() as f:
                cfg = f.read()
        if object:
            connect()
            # NOC modules
            from noc.sa.models.managedobject import ManagedObject

            mo = ManagedObject.objects.get(name=object)
            if not mo:
                self.die("Managed Object not found")
        elif profile:
            p = loader.get_profile(profile)
            if not p:
                self.die(f"Invalid profile: {profile}")
            if not cfg:
                self.die("Specify config file with --config option")
            # Mock up tokenizer
            connect()
            # NOC modules
            from noc.sa.models.managedobject import ManagedObject

            mo = ManagedObject.mock_object(profile=profile)
        else:
            self.die("Eigther object or profile must be set")
        tokenizer = mo.iter_config_tokens(config=cfg)
        for token in tokenizer:
            self.print(token)

    def handle_normalizer(
        self,
        object: str | None = None,
        profile: str | None = None,
        config: str | None = None,
        errors_policy: str | None = None,
        *args,
        **kwargs,
    ) -> None:
        cfg = None
        if config:
            if not Path(config).exists():
                self.die(f"File not found: {config}")
            with Path(config).open() as f:
                cfg = f.read()
        if object:
            # NOC modules
            from noc.sa.models.managedobject import ManagedObject

            connect()
            mo = ManagedObject.objects.get(name=object)
            if not mo:
                self.die("Managed Object not found")
        elif profile:
            p = loader.get_profile(profile)
            if not p:
                self.die(f"Invalid profile: {profile}")
            if not cfg:
                self.die("Specify config file with --config option")
            # Mock up tokenizer
            connect()
            # NOC modules
            from noc.sa.models.managedobject import ManagedObject

            mo = ManagedObject.mock_object(profile=profile)
        else:
            self.die("Eigther object or profile must be set")
        normalizer = mo.iter_normalized_tokens(config=cfg, errors_policy=errors_policy)
        try:
            for token in normalizer:
                self.print(token)
        except StopIteration as e:
            self.print(f"Stop processing when error: {e}")

    def handle_query(
        self,
        object: str | None = None,
        profile: str | None = None,
        config: str | None = None,
        query: str | None = None,
        *args,
        **kwargs,
    ) -> None:
        cfg = None
        if config:
            if not Path(config).exists():
                self.die(f"File not found: {config}")
            with Path(config).open() as f:
                cfg = f.read()
        if object:
            connect()
            # NOC modules
            from noc.sa.models.managedobject import ManagedObject

            mo = ManagedObject.objects.get(name=object)
            if not mo:
                self.die("Managed Object not found")
        elif profile:
            p = loader.get_profile(profile)
            if not p:
                self.die(f"Invalid profile: {profile}")
            if not cfg:
                self.die("Specify config file with --config option")
            # Mock up tokenizer
            connect()
            # NOC modules
            from noc.sa.models.managedobject import ManagedObject

            mo = ManagedObject.mock_object(profile=profile)
        else:
            self.die("Eigther object or profile must be set")
        confdb = mo.get_confdb()
        headers = []
        table = []
        width = []
        for r in confdb.query(query):
            row = []
            for key in r:
                if key not in headers:
                    headers.append(key)
                    width.append(40)
                row.insert(headers.index(key), r[key])
            table.append(row)
        if table:
            self.print("Result:\n", format_table(width, [headers, *table]))
        else:
            self.print("Result:")

    def handle_dump(
        self, object: str | None = None, show_hints: bool = False, *args, **kwargs
    ) -> None:
        if object:
            connect()
            # NOC modules
            from noc.sa.models.managedobject import ManagedObject

            mo = ManagedObject.objects.get(name=object)
            if not mo:
                self.die("Managed Object not found")
        confdb = mo.get_confdb(cleanup=not show_hints)
        self.print(confdb.dump())
