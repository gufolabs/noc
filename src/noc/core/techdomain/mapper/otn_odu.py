# ----------------------------------------------------------------------
# OTNODUMapper class
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules

# NOC modules
from noc.models.channel import Channel
from noc.models.endpoint import Endpoint as DBEndpoint
from noc.models.object import Object

from ..controller.base import Endpoint
from ..controller.otn_odu import OTNODUController
from .base import BaseMapper


class DWDMOdUMapper(BaseMapper):
    name = "otn_odu"

    def render(
        self,
        start: Endpoint | None = None,
        end: Endpoint | None = None,
    ) -> None:
        def node_label(obj: Object) -> str:
            o_name = " > ".join(obj.get_local_name_path(True))
            model = obj.model.get_short_label()
            label = f"{o_name}\\n{model}"
            mode = obj.get_mode()
            if mode:
                label = f"{label} [{mode}]"
            return label

        def q_disc_forward(d: str) -> str:
            try:
                _, o, i = d.split("::")
                i_c, i_n = i.split("-")
                return f"{i_c}({i_n}) \u2192 {o}"
            except ValueError:
                return d

        def q_disc_reverse(d: str) -> str:
            try:
                _, o, i = d.split("::")
                i_c, i_n = i.split("-")
                return f"{o} \u2190 {i_c}({i_n})"
            except ValueError:
                return d

        def get_client_protocol(ch: Channel) -> str | None:
            for p in ch.params:
                if p.name == "client_protocol":
                    v = p.value
                    if v and v.startswith("TransEth"):
                        v = v[8:] + "E"
                    return v
            return None

        def q_uni(v: str) -> str:
            if client_protocol:
                return f"{v}\n({client_protocol})"
            return v

        db_ep = DBEndpoint.objects.filter(channel=self.channel.id).first()
        if db_ep is None:
            msg = f"DBEndpoint for channel {self.channel.id} not found"
            raise ValueError(msg)
        controller = OTNODUController()
        path = list(controller.iter_path(Endpoint.from_resource(db_ep.resource)))
        # Client protocol
        client_protocol = get_client_protocol(self.channel)
        # Starting node
        self.add_subgraph(
            {
                "name": "cluster_start",
                "graphAttributes": {"label": node_label(path[0].object), "bgcolor": "#bec3c6"},
                "nodes": [
                    self.add_port(
                        "start_odu",
                        label=q_uni(path[0].input),
                        resource=path[0].object.as_resource(path[0].input),
                    ),
                    self.add_port(
                        "start_otu",
                        label=path[0].output,
                        resource=path[0].object.as_resource(path[0].output),
                    ),
                ],
            }
        )
        # Ending node
        self.add_subgraph(
            {
                "name": "cluster_end",
                "graphAttributes": {"label": node_label(path[1].object), "bgcolor": "#bec3c6"},
                "nodes": [
                    self.add_port(
                        "end_odu",
                        label=q_uni(path[1].output),
                        resource=path[1].object.as_resource(path[1].output),
                    ),
                    self.add_port(
                        "end_otu",
                        label=path[1].input,
                        resource=path[1].object.as_resource(path[1].input),
                    ),
                ],
            }
        )
        start_channel = path[0].channel
        if start_channel is not None and start_channel.discriminator:
            otu = start_channel.discriminator.split("::")[-1]
            if client_protocol == "10GE" and otu == "OTU2":
                otu = "OTU2e"
        # Channel node
        self.add_channel("otu", channel=start_channel)
        self.add_edge(
            start="start_odu",
            end="start_otu",
            label=q_disc_forward(path[0].input_discriminator),
            style="dashed",
        )
        self.add_edge(
            start="end_otu",
            end="end_odu",
            label=q_disc_reverse(path[1].input_discriminator),
            style="dashed",
        )
        self.add_edge(start="start_otu", end="otu", penwidth=2)
        self.add_edge(start="otu", end="end_otu", penwidth=2)
