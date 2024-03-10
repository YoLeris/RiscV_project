from pyuvm import *
from .riscv_instruction_seq_item import RiscVInstructionSeqItem
import random
from sequence.riscv_instruction_seq_item import available_riscv_instr


class Seq(uvm_sequence):
    def __init__(self, name="uvm_sequence"):
        super().__init__(name)

    async def body(self):
        for _ in range(1000):
            instr :RiscVInstructionSeqItem = random.choice(available_riscv_instr)()
            tr = RiscVInstructionSeqItem("cmd_tr", instr=instr)
            await self.start_item(tr)
            tr.randomize()
            await self.finish_item(tr)
