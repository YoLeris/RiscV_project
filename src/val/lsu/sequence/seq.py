from pyuvm import *
from .seq_item import SeqItem
from env.ops import LSUOps


list_operation = [LSUOps.LW, LSUOps.LHU, LSUOps.LH, LSUOps.LBU, LSUOps.LB, LSUOps.SW, LSUOps.SH, LSUOps.SB]

class PositiveSeq(uvm_sequence):
    def __init__(self, name="uvm_sequence", nb=100):
        super().__init__(name)
        self.nb = nb

    async def body(self):
        for op in list_operation:
            for _ in range(self.nb):
                cmd_tr :SeqItem = SeqItem("cmd_tr")
                await self.start_item(cmd_tr)
                cmd_tr.operation = op
                cmd_tr.randomize()
                await self.finish_item(cmd_tr)
