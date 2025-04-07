import random
from sequence.riscv_instruction_base import RiscVInstruction

class I_typeRiscVInstruction(RiscVInstruction):
    def __init__(self, opcode: int, funct3 :int, name :str, avoid_same_reg :bool = False):
        super().__init__(opcode, name)
        if funct3 < 0 or funct3 & (~7):
            raise ValueError(f"Incorrect value for the funct3 : {funct3}")
        self.__funct3 = funct3
        self.__rd = 0
        self.__rs1 = 0
        self.__imm = 0
        self.avoid_same_reg :bool = avoid_same_reg
        # self.__name = name
    
    def randomize(self, rd_reg_to_avoid :list = None):
        self.imm = random.getrandbits(12)
        print(f"register to avoid {rd_reg_to_avoid}")
        while True:
            self.rs1 = random.getrandbits(5)
            self.rd = random.getrandbits(5)
            if self.avoid_same_reg:
                if self.rd == self.rs1:
                    continue
            if rd_reg_to_avoid is None:
                return
            if not (self.rs1 in rd_reg_to_avoid or self.rd in rd_reg_to_avoid):
                return
    
    @property
    def instruction_value(self):
        val = self.opcode | (self.rd << 7) | (self.__funct3 << 12) | (self.rs1 << 15) | (self.imm << 20)
        return val 
    
    @instruction_value.setter
    def instruction_value(self, val :int):
        self.rd = (val & 0xf80) >> 7
        self.rs1 = (val & 0xf8000) >> 15
        self.imm = (val & 0xfff00000) >> 20 
    
    @property
    def rd(self):
        return self.__rd
    
    @rd.setter
    def rd(self, val :int):
        if val < 0 or val >= 32:
            raise ValueError(f"Incorrect value for a register index")
        self.__rd = val
    
    @property
    def rs1(self):
        return self.__rs1
    
    @rs1.setter
    def rs1(self, val :int):
        if val < 0 or val >= 32: 
            raise ValueError(f"Incorrect value for a register index")
        self.__rs1 = val
    
    @property
    def imm(self):
        return self.__imm
    
    @property
    def signed_extended_immediate(self):
        if self.__imm & (1 << 11):
            return ~((1 << 12) - 1) | self.__imm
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
        return f"0x{self.instruction_value:08X} : {self.name} x{self.rd}, x{self.rs1}, 0x{self.imm:03X}"

class I_SHIFT_typeRiscVInstruction(I_typeRiscVInstruction):
    def __init__(self, opcode: int, funct3 :int, name :str, imm7: int):
        super().__init__(name=name, opcode=opcode, funct3=funct3)
        self.imm7 = imm7 & 0x7f
        self.__imm = 0
    
    @property
    def imm(self):
        return self.__imm + (self.imm7 << 5)
    
    @imm.setter
    def imm(self, val:int):
        if val < 0:
            self.__imm = 0
        elif val >= 2**5:
            self.__imm = val % 2**5
        else:
            self.__imm = val


class JALR(I_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="JALR", opcode = 0b1100111, funct3 = 0b000)

class ADDI(I_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="ADDI", opcode = 0b0010011, funct3 = 0b000)

class SLTI(I_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="SLTI", opcode = 0b0010011, funct3 = 0b010)

class SLTIU(I_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="SLTIU", opcode = 0b0010011, funct3 = 0b011)

class XORI(I_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="XORI", opcode = 0b0010011, funct3 = 0b100)

class ORI(I_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="ORI", opcode = 0b0010011, funct3 = 0b110)

class ANDI(I_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="ANDI", opcode = 0b0010011, funct3 = 0b111)

class SLLI(I_SHIFT_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="SLLI", opcode = 0b0010011, funct3 = 0b001, imm7 = 0)

class SRLI(I_SHIFT_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="SRLI", opcode = 0b0010011, funct3 = 0b101, imm7 = 0)

class SRAI(I_SHIFT_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="SRAI", opcode = 0b0010011, funct3 = 0b101, imm7 = 0b0100000)

class LB(I_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="LH", opcode = 0b0000011, funct3 = 0b000, avoid_same_reg=True)

class LH(I_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="LH", opcode = 0b0000011, funct3 = 0b001, avoid_same_reg=True)

class LW(I_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="LW", opcode = 0b0000011, funct3 = 0b010, avoid_same_reg=True)

class LBU(I_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="LBU", opcode = 0b0000011, funct3 = 0b100, avoid_same_reg=True)

class LHU(I_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="LHU", opcode = 0b0000011, funct3 = 0b101, avoid_same_reg=True)