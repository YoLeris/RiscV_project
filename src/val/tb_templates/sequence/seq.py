from pyuvm import *
from val.tb_templates.sequence.seq_item import SeqItem
from val.tb_templates.env.ops import Ops


class Seq(uvm_sequence):
    def __init__(self, name="uvm_sequence"):
        super().__init__(name)

    async def body(self):
        cmd_tr = SeqItem("cmd_tr")
        await self.start_item(cmd_tr)
        cmd_tr.randomize()
        await self.finish_item(cmd_tr)
