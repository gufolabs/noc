# ----------------------------------------------------------------------
# mib API
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt
import re
import shutil
import subprocess
from importlib.machinery import SourceFileLoader
from pathlib import Path
from typing import Any

# Third-party modules
from fastapi import APIRouter

# NOC modules
from noc.config import config
from noc.core.error import ERR_MIB_MISSED, ERR_MIB_NOT_FOUND, ERR_MIB_TOOL_MISSED
from noc.core.fileutils import safe_rewrite, temporary_file
from noc.core.service.jsonrpcapi import JSONRPCAPI, api
from noc.models.mib import MIB

router = APIRouter()


class MIBAPI(JSONRPCAPI):
    """
    MIB API
    """

    api_name = "api_mib"
    api_description = "Service MIB API"
    openapi_tags = ["JSON-RPC API"]
    url_path = "/api/mib"
    auth_required = False

    rx_module_not_found = re.compile(b"{module-not-found}.*`([^']+)'")
    rx_macro_not_imported = re.compile(b"{macro-not-imported}.*`([^']+)'.+`([^']+)'")
    rx_illegal_subtype = re.compile(b"{subtype-enumeration-illegal}.*`([^']+)'")
    rx_object_identifier_unknown = re.compile(b"{object-identifier-unknown}.*`([^']+)'")
    rx_oid = re.compile(r"^\d+(\.\d+)+")

    SMI_ENV = {"SMIPATH": config.path.mib_path}

    def get_path(self, name):
        """
        Get Full file path for MIB name
        Args:
            name: MIB name
        Returns:
            path
        """
        return str(Path(config.path.mib_path) / f"{name}.mib")

    @api
    def get_text(self, name) -> dict[str, Any]:
        """
        Get MIB text
        Args:
            name: MIB name
        """
        path = self.get_path(name)
        if Path(path).exists():
            with Path(path).open() as f:
                return {"status": True, "data": f.read()}
        return {"status": False, "msg": "Not found", "code": ERR_MIB_NOT_FOUND}

    @api
    def compile(self, data) -> dict[str, Any]:
        """
        Compile MIB, upload to database and store MIB file
        Args:
            data: MIB text
        """
        if config.path.smilint and Path(config.path.smilint).exists():
            smilint_path = config.path.smilint
        else:
            smilint_path = shutil.which("smilint")
            if not smilint_path:
                self.logger.error("Can't find smilint executable")
                return {"status": False, "msg": "smilint is missed", "error": ERR_MIB_TOOL_MISSED}
        if config.path.smidump and Path(config.path.smidump).exists():
            smidump_path = config.path.smidump
        else:
            smidump_path = shutil.which("smidump")
            if not smidump_path:
                self.logger.error("Can't find smidump executable")
                return {"status": False, "msg": "smidump is missed", "error": ERR_MIB_TOOL_MISSED}
        # Normalize input
        if isinstance(data, bytes):
            data = MIB.guess_encoding(data)
        # Put data to temporary file
        with temporary_file(data) as tmp_path:
            # Pass MIB through smilint to detect missed modules
            self.logger.info("Pass MIB through smilint to detect missed modules")
            f = subprocess.Popen(
                [smilint_path, "-m", tmp_path], stderr=subprocess.PIPE, env=self.SMI_ENV
            ).stderr
            for line in f:
                match = self.rx_module_not_found.search(line.strip())
                if match:
                    self.logger.error("Required MIB missed: %s", match.group(1))
                    return {
                        "status": False,
                        "msg": f"Required MIB missed: {match.group(1)}",
                        "code": ERR_MIB_MISSED,
                    }
                match = self.rx_macro_not_imported.search(line.strip())
                if match:
                    self.logger.error(
                        "Macro '%s' (%s) has not been imported",
                        match.group(1),
                        match.group(2),
                    )
                    # return {
                    #     "status": False,
                    #     "msg": "Macro '%s' (%s) has not been imported" % (
                    #         match.group(1), match.group(2)),
                    #     "code": ERR_MIB_MISSED,
                    # }
                match = self.rx_illegal_subtype.search(line.strip())
                if match:
                    return {
                        "status": False,
                        "msg": f"Illegal subtype: {match.group(1)}",
                        "code": ERR_MIB_MISSED,
                    }
                match = self.rx_object_identifier_unknown.search(line.strip())
                if match:
                    self.logger.warning("Object Identifier unknown: %s", match.group(1))
                    # return {
                    #     "status": False,
                    #     "msg": "Object Identifier unknown: %s" % match.group(1),
                    #     "code": ERR_MIB_MISSED,
                    # }
            self.logger.debug("Convert MIB to python module and load")
            # Convert MIB to python module and load
            with temporary_file() as py_path:
                subprocess.check_call(
                    [smidump_path, "-k", "-q", "-f", "python", "-o", py_path, tmp_path],
                    env=self.SMI_ENV,
                )
                with Path(py_path).open() as f:
                    p_data = f.read().encode()
                with Path(py_path).open("wb") as f:
                    f.write(p_data)
                m = SourceFileLoader("mib", py_path).load_module()
            # NOW we can deduce module name
            mib_name = m.MIB["moduleName"]
            # Check module dependencies
            depends_on = {}  # MIB Name -> Object ID
            self.logger.debug("Check module dependencies: %s", m.MIB.get("imports", ""))
            if "imports" in m.MIB:
                for i in m.MIB["imports"]:
                    if "module" not in i:
                        continue
                    rm = i["module"]
                    if rm in depends_on:
                        continue
                    md = MIB.get_by_name(rm)
                    if md is None:
                        return {
                            "status": False,
                            "msg": f"Required MIB missed: {rm}",
                            "code": ERR_MIB_MISSED,
                        }
                    depends_on[rm] = md
            # Get MIB latest revision date
            # fmt: off
            try:
                last_updated = dt.datetime.strptime(
                    max([x["date"] for x in m.MIB[mib_name]["revisions"]]), "%Y-%m-%d %H:%M"
                )
            except (ValueError, KeyError):
                last_updated = dt.datetime(year=1970, month=1, day=1)
            # fmt: on
            self.logger.debug("Extract MIB typedefs")
            # Extract MIB typedefs
            typedefs = {}
            if "typedefs" in m.MIB:
                for t in m.MIB["typedefs"]:
                    typedefs[t] = MIB.parse_syntax(m.MIB["typedefs"][t])
            # Check mib already uploaded
            mib_description = m.MIB[mib_name].get("description", None)
            mib = MIB.objects.filter(name=mib_name).first()
            if mib is not None:
                mib.description = mib_description
                mib.last_updated = last_updated
                mib.depends_on = sorted(depends_on)
                mib.typedefs = typedefs
                mib.save()
                # Delete all MIB Data
                mib.clean()
            else:
                # Create MIB
                mib = MIB(
                    name=mib_name,
                    description=mib_description,
                    last_updated=last_updated,
                    depends_on=sorted(depends_on),
                    typedefs=typedefs,
                )
                mib.save()
            self.logger.debug("Upload MIB data %s", m.MIB)
            # Upload MIB data
            cdata = []
            for i in ["nodes", "notifications"]:
                if i in m.MIB:
                    cdata += [
                        {
                            "name": f"{mib_name}::{node}",
                            "oid": v["oid"],
                            "description": v.get("description"),
                            "syntax": (
                                MIB.parse_syntax(v["syntax"]["type"]) or None
                                if "syntax" in v
                                else None
                            ),
                        }
                        for node, v in m.MIB[i].items()
                    ]
            mib.load_data(cdata)
            # Move file to permanent place
            safe_rewrite(self.get_path(mib_name), data)
        return {"status": True, "mib": mib_name}

    @api
    def lookup(self, oid):
        """
        Convert oid to symbolic name and vise versa
        """
        if self.rx_oid.match(oid):
            # oid -> name
            name = MIB.get_name(oid)
        else:
            name = oid
            oid = MIB.get_oid(name)
        if oid and name:
            return {"status": True, "oid": oid, "name": name}
        return {"status": False}


# Install endpoints
MIBAPI(router)
