import random
from sequence.riscv_instruction_base import RiscVInstruction


class R_typeRiscVInstruction(RiscVInstruction):
    def __init__(self, opcode: int, funct3 :int, funct7 :int, name :str):
        super().__init__(opcode, name)
        if funct3 < 0 or funct3 & (~7):
            raise ValueError(f"Incorrect value for the funct3 : {funct3}")
        self.__funct3 = funct3
        if funct7 < 0 or funct7 & (~127):
            raise ValueError(f"Incorrect value for the funct7 : {funct7}")
        self.__funct7 = funct7
        self.__rd = 0
        self.__rs1 = 0
        self.__rs2 = 0
        # self.__name = name
    
    def randomize(self, rd_reg_to_avoid :list = None):
        self.rd = random.getrandbits(5)
        print(f"register to avoid {rd_reg_to_avoid}")
        while True:
            self.rs1 = random.getrandbits(5)
            self.rs2 = random.getrandbits(5)
            if rd_reg_to_avoid is None:
                return
            if not ((self.rs1 in rd_reg_to_avoid) or (self.rs2 in rd_reg_to_avoid)):
                return
    
    @property
    def instruction_value(self):
        val = self.opcode | (self.rd << 7) | (self.__funct3 << 12) | (self.rs1 << 15) | (self.rs2 << 20) | (self.__funct7 << 25)
        return val 
    
    @instruction_value.setter
    def instruction_value(self, val :int):
        self.rd = (val & 0xf80) >> 7
        self.rs1 = (val & 0xf8000) >> 15
        self.rs2 = (val & 0x1f00000) >> 20 
    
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
    def rs2(self):
        return self.__rs2
    
    @rs2.setter
    def rs2(self, val :int):
        if val < 0 or val >= 32:
            raise ValueError(f"Incorrect value for a register index")
        self.__rs2 = val

    @property
    def funct3(self):
        return self.__funct3

    @property
    def funct7(self):
        return self.__funct7
    
    def __repr__(self) -> str:
        return f"0x{self.instruction_value:08X} : {self.name} x{self.rd}, x{self.rs1}, x{self.rs2}"


class ADD(R_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="ADD", opcode = 0b0110011, funct3 = 0b000, funct7 = 0b0000000)

class SUB(R_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="SUB", opcode = 0b0110011, funct3 = 0b000, funct7 = 0b0100000)

class SLL(R_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="SLL", opcode = 0b0110011, funct3 = 0b001, funct7 = 0b0000000)

class SRL(R_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="SRL", opcode = 0b0110011, funct3 = 0b101, funct7 = 0b0000000)

class SRA(R_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="SRA", opcode = 0b0110011, funct3 = 0b101, funct7 = 0b0100000)

class AND(R_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="AND", opcode = 0b0110011, funct3 = 0b111, funct7 = 0b0000000)
    

class OR(R_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="OR", opcode = 0b0110011, funct3 = 0b110, funct7 = 0b0000000)
    

class XOR(R_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="XOR", opcode = 0b0110011, funct3 = 0b100, funct7 = 0b0000000)
        
class SLT(R_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="SLT", opcode = 0b0110011, funct3 = 0b010, funct7 = 0b0000000)
        
class SLTU(R_typeRiscVInstruction):
    def __init__(self):
        super().__init__(name="SLTU", opcode = 0b0110011, funct3 = 0b011, funct7 = 0b0000000)