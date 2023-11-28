from pyuvm import *
from sequence.alu_seq_item import AluSeqItem, AluSeqOverflowAdd, AluSeqNegativeSub
from env.alu_ops import AluOps


class AluSeqOp(uvm_sequence):
    def __init__(self, name="uvm_sequence", nb=1000, op=AluOps.ADD, secondItem=None):
        super().__init__(name)
        self.nb_trans = nb
        self.op = op
        self.overflowItem = secondItem

    async def body(self):
        for _ in range(self.nb_trans):
            cmd_tr = AluSeqItem("cmd_tr")
            await self.start_item(cmd_tr)
            cmd_tr.randomize()
            cmd_tr.operation = self.op      
            await self.finish_item(cmd_tr)
        if self.overflowItem is not None:
            for _ in range(self.nb_trans):
                cmd_tr = self.overflowItem("cmd_tr")
                await self.start_item(cmd_tr)
                cmd_tr.randomize()
                cmd_tr.operation = self.op    
                await self.finish_item(cmd_tr)

class AluSeqAllOp(uvm_sequence):
    def __init__(self, name="uvm_sequence", nb=1000):
        super().__init__(name)
        self.nb_trans = nb

    async def body(self):
        seqr = ConfigDB().get(None, "", "ALU_SEQR")
        for op in list(AluOps):
            if op == AluOps.ADD:
                seq = AluSeqOp(f"AluSeq{op.name}", nb=self.nb_trans, op=op, secondItem=AluSeqOverflowAdd)
            if op == AluOps.SUB:
                seq = AluSeqOp(f"AluSeq{op.name}", nb=self.nb_trans, op=op, secondItem=AluSeqNegativeSub)
            seq = AluSeqOp(f"AluSeq{op.name}", nb=self.nb_trans, op=op)
            await seq.start(seqr)
