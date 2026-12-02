# NOC modules
from noc.core.profile.base import BaseProfile


class TangramGT21Profile(BaseProfile):
    name = "Tangram.GT21"

    pattern_more = [(rb"CTRL\+C.+?a All", b"\n")]
    pattern_prompt = rb"^>"
