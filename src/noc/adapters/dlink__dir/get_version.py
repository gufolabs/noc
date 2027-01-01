# ---------------------------------------------------------------------
# DLink.DIR.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.script.http.base import HTTPError

from .profile import DLinkDIRProfile


class Script(BaseGetVersion[DLinkDIRProfile]):
    name = "DLink.DIR.get_version"
    cache = True

    def execute(self, **kwargs) -> GetVersion:
        baseURL = "/cliget.cgi?cmd="
        r = {"vendor": "DLink", "platform": "DIR Undefined", "version": ""}

        param = {"platform": "$sys_model", "hw_ver": "$hw_cver", "version": "$sw_ver"}
        # /cliget.cgi?cmd=$sys_model%;echo"%;$hw_cver%;echo"%;$sw_ver%;echo"
        req = "%;".join("%;".join((param[p], 'echo"')) for p in param)

        urlpath = baseURL + req + ";"
        self.logger.debug("URL path is: %s", urlpath)
        try:
            rr = self.http.get(urlpath)
        except HTTPError:
            return {"vendor": "DLink", "version": "", "platform": ""}
        rr = rr.splitlines()

        self.logger.debug("Result: %s ", rr)
        if rr:
            r = {
                "vendor": "DLink",
                "platform": rr[0],
                "version": rr[2],
                "attributes": {"HW version": rr[1]},
            }
        return cast("GetVersion", r)
