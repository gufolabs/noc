# ---------------------------------------------------------------------
# Base dynamic dashboard
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules

# Python modules
import logging
from importlib.resources import files
from importlib.resources.abc import Traversable
from typing import Any

# Third-party modules
# Third-Party modules
import orjson

BAD_CHARS = "!\"%'()+,:;<>?@^`{|}~\\\n\r"


class BaseDashboard:
    name = None

    class NotFound(Exception):
        pass

    def __init__(self, object, extra_template=None, extra_vars=None) -> None:
        self.object = self.resolve_object(object)
        self.extra_template = extra_template
        self.extra_vars = extra_vars
        self.logger = logging.getLogger(f"dashboard.{self.name}")
        self.object_data = self.resolve_object_data(object)
        self.templates_path = ""
        self.templates = self.load_templates()

    def resolve_object(self, object):
        """
        Resolve symbolic object link to name
        """
        return object

    def resolve_object_data(self, object) -> dict[str, Any]:
        """
        Return Dictionary with data for grafana templating section
        """
        return {}

    def render(self) -> None:
        """
        Render dashboard and return grafana's dashboard JSON
        """
        return

    def load_templates(self):
        """
        Load dashboard templates from path and return template dict, key is folder.filename without .json
        """

        def load_file(file: Traversable) -> None:
            if file.suffix == ".json":
                with file.open() as data_file:
                    try:
                        t[file.name.split(".")[0]] = orjson.loads(data_file.read())
                    except ValueError:
                        self.logger.error(
                            "Dashboard template file '%s' not contains valid JSON", file
                        )
            else:
                self.logger.info("Extension file '%s' is not .json", file)

        for prefix in ("noc.custom", "noc"):
            t_path = self.templates_path or "services.web.apps.pm.ddash.dashboards.templates"
            pkg: str = f"{prefix}.{t_path}"
            try:
                templates_dir: Traversable = files(pkg)
            except ModuleNotFoundError:
                self.logger.warning("Templates path '%s' is not exist", pkg)
                continue
            t = {}
            for f in templates_dir.iterdir():
                if f.is_file():
                    load_file(f)
                elif f.is_dir():
                    for fl in f.iterdir():
                        if fl.is_file():
                            load_file(fl)
            return t
        return {}

    def str_cleanup(self, data, remove_letters=None, translate_to=None):
        if data:
            remove_letters = remove_letters or BAD_CHARS
            translate_table = {ord(char): translate_to for char in remove_letters}
            return data.translate(translate_table)
        return data
