import random
from sequence.riscv_instruction_base import RiscVInstruction

class S_typeRiscVInstruction(RiscVInstruction):
    def __init__(self, opcode: int, funct3 :int, name :str, avoid_same_reg :bool = False):
        super().__init__(opcode, name)
        if funct3 < 0 or funct3 & (~7):
            raise ValueError(f"Incorrect value for the funct3 : {funct3}")
        self.__funct3 = funct3
        self.__rs1 = 0
        self.__rs2 = 0
        self.__imm = 0
        self.avoid_same_reg :bool = avoid_same_reg
        # self.__name = name
    
    def randomize(self, rd_reg_to_avoid :list = None):
        self.imm = random.getrandbits(12)
        print(f"register to avoid {rd_reg_to_avoid}")
        while True:
            self.rs1 = random.getrandbits(5)
            self.rs2 = random.getrandbits(5)
            if self.avoid_same_reg:
                if self.rs2 == self.rs1:
                    continue
            if rd_reg_to_avoid is None:
                return
            if not (self.rs1 in rd_reg_to_avoid or self.rs2 in rd_reg_to_avoid):
                return
    
    @property
    def instruction_value(self):
        val = self.opcode | ((self.imm & 0x1f) << 7) | (self.__funct3 << 12) | (self.rs1 << 15) | (self.rs2 << 20) | (((self.imm & 0xfe0) >> 5) << 25)
        return val 
    
    @instruction_value.setter
    def instruction_value(self, val :int):
        self.rs1 = (val >> 15) & 0x1f
        self.rs2 = (val >> 20) & 0x1f
        self.imm = ((val >> 7) & 0x1f) | (((val >> 25) & 0x7f) << 5)
    
    @property
    def rs1(self):
        return self.__rs1
    
    @rs1.setter
    def rs1(self, val :int):
        if val < 0 or val >= 32: 
            raise ValueError(f"Incorrect value for a register index")
        self.__rs1 = val
    
    @property
    def rs2(self):
        return self.__rs2
    
    @rs2.setter
    def rs2(self, val :int):
        if val < 0 or val >= 32:
            raise ValueError(f"Incorrect value for a register index")
        self.__rs2 = val
    
    @property
    def imm(self):
        return self.__imm
    
    @imm.setter
    def imm(self, val :int):
        if val < 0 or val >= 2**12:
            raise ValueError(f"Incorrect value for an immediate")
        self.__imm = val

    @property
    def funct3(self):
        return self.__funct3
    
    def __repr__(self) -> str:
        return f"0x{self.instruction_value:08X} : {self.name} x{self.rs1}, x{self.rs2}, 0x{self.imm:03X}"


class SW(S_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="SW", opcode = 0b0100011, funct3 = 0b010, avoid_same_reg=True)

class SH(S_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="SH", opcode = 0b0100011, funct3 = 0b101, avoid_same_reg=True)

class SB(S_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="SB", opcode = 0b0100011, funct3 = 0b100, avoid_same_reg=True)