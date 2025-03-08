import random
from sequence.riscv_instruction_base import RiscVInstruction
from cocotb.types import LogicArray
from cocotb.types.range import Range

class J_typeRiscVInstruction(RiscVInstruction):
    def __init__(self, opcode: int, name :str):
        super().__init__(opcode, name)
        self.__rd = 0
        self.__imm = 0
    
    def randomize(self, rd_reg_to_avoid :list = None):
        self.imm = random.getrandbits(21) & ~1
        print(f"register to avoid {rd_reg_to_avoid}")
        while True:
            self.rd = random.getrandbits(5)
            if rd_reg_to_avoid is None:
                return
            if not (self.rd in rd_reg_to_avoid):
                return
    
    @property
    def instruction_value(self):
        val = self.opcode | (self.rd << 7)
        
        val = LogicArray(val, Range(32, 'downto', 0))
        imm = LogicArray(self.imm, Range(32, 'downto', 0))
        val[19:12] = imm[19:12]
        val[20] = imm[11]
        val[30:21] = imm[10:1]
        val[31] = imm[20]
        return int(val[31:0].integer)
    
    @instruction_value.setter
    def instruction_value(self, val :int):
        print(val)
        val = LogicArray(val, Range(32, 'downto', 0))
        self.rd = int(val[11:7].integer)
        temp = LogicArray(0, Range(21, 'downto', 0))
        temp[10:1] = val[30:21]
        temp[11] = val[20]
        temp[19:12] = val[19:12]
        temp[20] = val[31]
        self.imm = int(temp[20:0].integer) 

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
        if self.__imm & (1 << 20):
            return ~((1 << 21) - 1) | self.__imm
        return self.__imm
    
    @imm.setter
    def imm(self, val :int):
        if val < 0 or val >= 2**21:
            raise ValueError(f"Incorrect value for an immediate")
        self.__imm = val
    
    def __repr__(self) -> str:
        return f"0x{self.instruction_value:08X} : {self.name} x{self.rd}, 0x{self.imm:06X}"


class JAL(J_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="JAL", opcode = 0b1101111)