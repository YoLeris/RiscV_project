from pyuvm import *
from .seq_item import SeqItem
from env.ops import Ops


class ResetSeq(uvm_sequence):
    def __init__(self, name="uvm_sequence"):
        super().__init__(name)

    async def body(self):
        cmd_tr = SeqItem("cmd_tr", 1)
        await self.start_item(cmd_tr)
        await self.finish_item(cmd_tr)
        cmd_tr = SeqItem("cmd_tr", 0)
        await self.start_item(cmd_tr)
        await self.finish_item(cmd_tr)
