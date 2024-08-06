from abc import ABC, abstractmethod
from sequence.riscv_instr_testing_setup import SetupRISCVInstructionTesting
import enum

@enum.unique
class InstructionType(enum.IntEnum):
    R = 0
    I = 1
    S = 2
    B = 3
    U = 4
    J = 5

class RiscVInstruction(ABC):
    def __init__(self, opcode :int, name, instrSetup):
        if opcode < 0 or opcode & (~127):
            raise ValueError(f"Incorrect value for the opcode : {opcode}")
        self.opcode = opcode 
        self.name = name
        self.instrSetup = instrSetup
    
    @property
    @abstractmethod
    def instruction_value(self):
        pass 

    @instruction_value.setter
    @abstractmethod
    def instruction_value(self, val :int):
        pass 

    @abstractmethod
    def randomize(self):
        pass
