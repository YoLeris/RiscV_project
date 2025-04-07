import random
from sequence.riscv_instruction_base import RiscVInstruction
from cocotb.types import LogicArray
from cocotb.types.range import Range

class B_typeRiscVInstruction(RiscVInstruction):
    def __init__(self, opcode: int, funct3 :int, name :str):
        super().__init__(opcode, name)
        if funct3 < 0 or funct3 & (~7):
            raise ValueError(f"Incorrect value for the funct3 : {funct3}")
        self.__funct3 = funct3
        self.__rs1 = 0
        self.__rs2 = 0
        self.__imm = 0
        # self.__name = name
    
    def randomize(self, rd_reg_to_avoid :list = None):
        self.imm = random.getrandbits(13) & ~1
        while True:
            self.rs1 = random.getrandbits(5)
            self.rs2 = random.getrandbits(5)
            if rd_reg_to_avoid is None:
                return
            if not (self.rs1 in rd_reg_to_avoid or self.rs2 in rd_reg_to_avoid):
                return
    
    @property
    def instruction_value(self):        
        val = LogicArray(self.opcode, Range(31, 'downto', 0))
        imm = LogicArray(self.imm, Range(31, 'downto', 0))
        val[7] = imm[11]
        val[11:8] = imm[4:1]
        val[14:12] = LogicArray(self.funct3, Range(2, 'downto', 0)) 
        val[19:15] = LogicArray(self.rs1, Range(4, 'downto', 0)) 
        val[24:20] = LogicArray(self.rs2, Range(4, 'downto', 0)) 
        val[30:25] = imm[10:5]
        val[31] = imm[12]
        return int(val[31:0].integer)
    
    @instruction_value.setter
    def instruction_value(self, val :int):
        val = LogicArray(val, Range(32, 'downto', 0))
        self.rs1 = int(val[19:15].integer)
        self.rs2 = int(val[24:20].integer)
        temp = LogicArray(0, Range(13, 'downto', 0))
        temp[4:1] = val[11:8]
        temp[10:5] = val[30:25]
        temp[11] = val[7]
        temp[12] = val[31]
        self.imm = int(temp[12:0].integer)
    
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
    
    @property
    def signed_extended_immediate(self):
        if self.__imm & (1 << 12):
            return ~((1 << 13) - 1) | self.__imm
        return self.__imm
    
    @imm.setter
    def imm(self, val :int):
        if val < 0 or val >= 2**13:
            raise ValueError(f"Incorrect value for an immediate")
        self.__imm = val

    @property
    def funct3(self):
        return self.__funct3
    
    def __repr__(self) -> str:
        return f"0x{self.instruction_value:08X} : {self.name} x{self.rs1}, x{self.rs2}, 0x{self.imm:04X}"


class BEQ(B_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="BEQ", opcode = 0b1100011, funct3 = 0b000)

class BNE(B_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="BNE", opcode = 0b1100011, funct3 = 0b001)

class BLT(B_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="BLT", opcode = 0b1100011, funct3 = 0b100)

class BLTU(B_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="BLTU", opcode = 0b1100011, funct3 = 0b110)

class BGE(B_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="BGE", opcode = 0b1100011, funct3 = 0b101)

class BGEU(B_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="BGEU", opcode = 0b1100011, funct3 = 0b111)