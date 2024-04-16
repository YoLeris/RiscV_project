from pyuvm import *
from .riscv_instruction_seq_item import RiscVInstructionSeqItem
import random
from sequence.riscv_instruction_seq_item import available_riscv_instr


class InstructionTestingSeq(uvm_sequence):
    def __init__(self, name="uvm_sequence", instr=available_riscv_instr[0], nb=100):
        super().__init__(name)
        self.instr = instr
        self.nb = nb

    async def body(self):
        for _ in range(self.nb):
            instr = self.instr()
            tr = RiscVInstructionSeqItem(F"TR_{instr.name}", instr=instr)
            # print(f"Instruction {tr.get_name()} created")
            await self.start_item(tr)
            # print("transaction started")
            tr.randomize()
            # print(f"Transaction randomized")
            await self.finish_item(tr)
            # print(f"Transaction finished")
            

class AllInstructionTestingSeq(uvm_sequence):
    def __init__(self, name="uvm_sequence", nb=100):
        super().__init__(name)
        self.nb = nb

    async def body(self):
        for i in available_riscv_instr:
            seq = InstructionTestingSeq("instr_seq", instr=i, nb=self.nb)
            await seq.start(self.sequencer)
