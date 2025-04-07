from pyuvm import *
from sequence.riscv_instruction_base import RiscVInstruction
from sequence.riscv_instr_testing_setup import SetupRISCVInstructionTesting, SetupALUInstructionTesting, SetupLoadInstructionTesting, SetupStoreInstructionTesting, SetupJumpInstructionTesting, SetupBranchInstructionTesting, SetupLUIInstructionTesting, SetupAUIPCInstructionTesting
from sequence.riscv_instruction_r import ADD, SLT, SLTU, SUB, SLL, SRL, SRA, AND, OR, XOR
from sequence.riscv_instruction_i import ADDI, SLTI, SLTIU, XORI, ORI, ANDI, SLLI, SRLI, SRAI, LW, LHU, LBU, LH, LB, JALR
from sequence.riscv_instruction_s import SW, SH, SB
from sequence.riscv_instruction_j import JAL
from sequence.riscv_instruction_u import LUI, AUIPC
from sequence.riscv_instruction_b import BEQ, BNE, BLT, BLTU, BGE, BGEU


available_RVinstr = (LUI, AUIPC, ADD, SUB, SLL, SLT, SLTU, XOR, SRL, SRA, OR, AND, ADDI, SLTI, SLTIU, XORI, ORI, ANDI, SLLI, SRLI, SRAI, LB, LH, LW, LBU, LHU, SB, SH, SW, JAL, JALR, BEQ, BNE, BLT, BLTU, BGE, BGEU)

setupRVinstr_dict = {LUI : SetupLUIInstructionTesting,
                     AUIPC : SetupAUIPCInstructionTesting,
                     ADD : SetupALUInstructionTesting,
                     SUB : SetupALUInstructionTesting, 
                     SLL : SetupALUInstructionTesting,
                     SLT : SetupALUInstructionTesting,
                     SLTU : SetupALUInstructionTesting,
                     SRL : SetupALUInstructionTesting, 
                     SRA : SetupALUInstructionTesting, 
                     AND : SetupALUInstructionTesting, 
                     OR : SetupALUInstructionTesting, 
                     XOR : SetupALUInstructionTesting, 
                     ADDI : SetupALUInstructionTesting, 
                     SLTI : SetupALUInstructionTesting,
                     SLTIU : SetupALUInstructionTesting,
                     XORI : SetupALUInstructionTesting, 
                     ORI : SetupALUInstructionTesting, 
                     ANDI : SetupALUInstructionTesting, 
                     SLLI : SetupALUInstructionTesting, 
                     SRLI : SetupALUInstructionTesting, 
                     SRAI : SetupALUInstructionTesting,
                     LB : SetupLoadInstructionTesting,
                     LH : SetupLoadInstructionTesting,
                     LW : SetupLoadInstructionTesting,
                     LBU : SetupLoadInstructionTesting,
                     LHU : SetupLoadInstructionTesting,
                     SB : SetupStoreInstructionTesting,
                     SH : SetupStoreInstructionTesting,
                     SW : SetupStoreInstructionTesting,
                     JAL : SetupJumpInstructionTesting,
                     JALR : SetupJumpInstructionTesting,
                     BEQ : SetupBranchInstructionTesting,
                     BNE : SetupBranchInstructionTesting,
                     BLT : SetupBranchInstructionTesting,
                     BLTU : SetupBranchInstructionTesting,
                     BGE : SetupBranchInstructionTesting,
                     BGEU : SetupBranchInstructionTesting}



class RiscVInstructionSeqItem(uvm_sequence_item):
    unusable_register_fifo = []
    fifo_size = 3

    def __init__(self, name, instr :RiscVInstruction = AND()):
        super().__init__(name)
        self.rv_instr :RiscVInstruction = instr
        self.addr :int = 0
        print(type(instr))
        self.instrTesting :SetupRISCVInstructionTesting = setupRVinstr_dict[type(instr)](instr)
        print(type(self.instrTesting))
    
    def randomize(self, use_queue=True):
        # self.rv_instr = random.choice(list(InstrName))
        self.rv_instr.randomize(rd_reg_to_avoid=RiscVInstructionSeqItem.unusable_register_fifo if use_queue else None)
        self.instrTesting.randomize(RiscVInstructionSeqItem.unusable_register_fifo, RiscVInstructionSeqItem.fifo_size)

    
    def __repr__(self) -> str:
        s = f"RiscVInstructionSeqItem({self.name}, {self.rv_instr.__repr__()})"
        return s
    
    def __eq__(self, other):
        b = (other.rv_instr == self.rv_instr) and (self.instrTesting == other.instrTesting)
        return b

    def __str__(self):
        s = f"{self.get_name()} : @{self.addr:08X} {self.rv_instr} {self.instrTesting}"
        return s
    
    def clone(self):
        new :RiscVInstructionSeqItem= RiscVInstructionSeqItem(self.get_name(), self.rv_instr)
        new.copy(self)
        new.instrTesting = self.instrTesting.clone()
        new.addr = self.addr
        return new
    