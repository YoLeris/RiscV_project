from pyuvm import *
from sequence.riscv_instruction_base import RiscVInstruction
from sequence.riscv_instr_testing_setup import SetupRISCVInstructionTesting, SetupALUInstructionTesting
from sequence.riscv_instruction_r import ADD, SUB, SLL, SRL, SRA, AND, OR, XOR
from sequence.riscv_instruction_i import ADDI, XORI, ORI, ANDI, SLLI, SRLI, SRAI


available_riscv_instr = (ADD, SUB, SLL, SRL, SRA, AND, OR, XOR, ADDI, XORI, ORI, ANDI, SLLI, SRLI, SRAI)



class RiscVInstructionSeqItem(uvm_sequence_item):
    unusable_register_fifo = []
    fifo_size = 3

    def __init__(self, name, instr :RiscVInstruction = AND()):
        super().__init__(name)
        self.rv_instr :RiscVInstruction = instr
        self.addr :int = 0
        self.instrTesting :SetupRISCVInstructionTesting = self.rv_instr.instrTesting()
    
    def randomize(self, use_queue=True):
        # self.rv_instr = random.choice(list(InstrName))
        self.rv_instr.randomize(rd_reg_to_avoid=RiscVInstructionSeqItem.unusable_register_fifo if use_queue else None)
        self.instrTesting.randomize()

    
    def __repr__(self) -> str:
        s = f"RiscVInstructionSeqItem({self.name}, {self.rv_instr.__repr__()})"
        return s
    
    def __eq__(self, other):
        b = (other.rv_instr == self.rv_instr) and self.instrTesting == other.instrTesting
        return b

    def __str__(self):
        s = f"{self.get_name()} : @{self.addr} {self.rv_instr}"
        s += f"{self.instrTesting}"
        return s
    
    def clone(self):
        new :RiscVInstructionSeqItem= RiscVInstructionSeqItem(self.get_name(), self.rv_instr)
        new.copy(self)
        new.instrTesting = self.instrTesting.clone()
        return new
    