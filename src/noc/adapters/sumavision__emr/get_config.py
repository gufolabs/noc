# ---------------------------------------------------------------------
# SUMAVISION.EMR.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------
# __author__ = 'FeNikS'

# Python modules
import gzip
from ftplib import FTP
from pathlib import Path
from xml.dom.minidom import parseString

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

confdir = "para"
path_to_temp_files = "/tmp/noc"
path_to_files = "for_sumavision"


def check_path_existence(path) -> None:
    folders = path.split("/")
    path = "/"
    for folder in folders:
        if folder:
            path += folder + "/"
            if not Path(path).exists():
                Path(path).mkdir()


def clear_dir(path) -> None:
    p = Path(path)
    if not p.exists():
        return
    for element in p.iterdir():
        if not element.is_symlink() and element.is_dir():
            clear_dir(element)
        else:
            element.unlink()
    p.rmdir()


from .profile import SumavisionEMRProfile


class Script(BaseGetConfig[SumavisionEMRProfile]):
    name = "Sumavision.EMR.get_config"

    def execute(self, **kwargs) -> list[GetConfigItem] | str:
        try:
            host = self.access_profile.address
            login = self.access_profile.user
            password = self.access_profile.password
            temp_dir = f"{path_to_temp_files}/{path_to_files}/{host}/"
            clear_dir(temp_dir)
            check_path_existence(temp_dir)

            copy_files = []
            try:
                ftp = FTP(host, login, password)
                ftp.login()
                ftp.cwd(confdir)
                names = []

                ftp.retrlines("NLST", names.append)

                for name in names:
                    if name.endswith(".gz"):
                        copy_file_path = temp_dir + name
                        lf = Path(copy_file_path).open("wb")
                        ftp.retrbinary("RETR " + name, lf.write, 8 * 1024)
                        copy_files.append(copy_file_path)
            finally:
                ftp.quit()

            result = ""
            for path in copy_files:
                f = gzip.open(path)
                config = f.read()
                config = self.strip_first_lines(config, 1)
                try:
                    tree = parseString(config)
                    config = tree.toprettyxml()
                    config = self.strip_first_lines(config, 1)
                    result += config + "\n"
                except Exception:
                    pass
                finally:
                    f.close()
        finally:
            if temp_dir:
                clear_dir(temp_dir)

        return f"<root>\n{result}</root>"
