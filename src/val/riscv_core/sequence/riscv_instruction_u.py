import random
from sequence.riscv_instruction_base import RiscVInstruction
from cocotb.types import LogicArray
from cocotb.types.range import Range

class U_typeRiscVInstruction(RiscVInstruction):
    def __init__(self, opcode: int, name :str):
        super().__init__(opcode, name)
        self.__rd = 0
        self.__imm = 0
    
    def randomize(self, rd_reg_to_avoid :list = None):
        self.imm = random.getrandbits(32) & 0xfffff000
        while True:
            self.rd = random.getrandbits(5)
            if rd_reg_to_avoid is None:
                return
            if not (self.rd in rd_reg_to_avoid):
                return
    
    @property
    def instruction_value(self):
        val = LogicArray(0, Range(31, 'downto', 0))
        imm = LogicArray(self.imm, Range(31, 'downto', 0))
        val[6:0] = LogicArray(self.opcode, Range(6, 'downto', 0))
        val[11:7] = LogicArray(self.rd, Range(4, 'downto', 0))
        val[31:12] = imm[31:12]
        return int(val[31:0].integer)
    
    @instruction_value.setter
    def instruction_value(self, val :int):
        # print(val)
        val = LogicArray(val, Range(32, 'downto', 0))
        assert self.opcode == int(val[6:0].integer), f"Incorrect opcode {int(val[6:0].integer):07b} for instruction {self.name} (expected {self.opcode:07b})"
        self.rd = int(val[11:7].integer)
        self.imm = int(val[31:0].integer) & 0xfffff000

    @property
    def rd(self):
        return self.__rd
    
    @rd.setter
    def rd(self, val :int):
        if val < 0 or val >= 32:
            raise ValueError(f"Incorrect value for a register index")
        self.__rd = val
    
    @property
    def imm(self):
        return self.__imm
    
    @property
    def signed_extended_immediate(self):
        return self.__imm
    
    @imm.setter
    def imm(self, val :int):
        if val < 0 or val >= 2**32:
            raise ValueError(f"Incorrect value for an immediate")
        self.__imm = val
    
    def __repr__(self) -> str:
        return f"0x{self.instruction_value:08X} : {self.name} x{self.rd}, 0x{self.imm:08X}"


class LUI(U_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="LUI", opcode = 0b0110111)
        
class AUIPC(U_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="AUIPC", opcode = 0b0010111)