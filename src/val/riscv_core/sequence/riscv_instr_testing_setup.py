from abc import ABC, abstractmethod
from sequence.riscv_instruction_base import RiscVInstruction
from env.reg_backdoor_agent import RegisterBackdoorAgent
from env.mem_agent import SimpleMemAgent
import random

from env.Reg import Reg


class SetupRISCVInstructionTesting(ABC):
    def __init__(self, instrType :RiscVInstruction) -> None:
        self.instrType = instrType

    @abstractmethod
    def randomize(self):
        pass

    @abstractmethod
    def setupSystemForInstruction(self, reg :RegisterBackdoorAgent, mem :SimpleMemAgent):
        pass

    @abstractmethod
    def sampleInput(self, reg :RegisterBackdoorAgent, mem :SimpleMemAgent):
        pass

    @abstractmethod
    def sampleOutput(self, reg :RegisterBackdoorAgent, mem :SimpleMemAgent):
        pass

    @abstractmethod
    def clone(self):
        pass

    @abstractmethod
    def __eq__(self, other) -> bool:
        return False
    
    @abstractmethod
    def __str__(self) -> str:
        return ""
    

class SetupALUInstructionTesting(SetupRISCVInstructionTesting):

    def __init__(self, instrType: RiscVInstruction) -> None:
        super().__init__(instrType)
        self.__writeReg :list = None
        self.resultReg :Reg = None


    def randomize(self, unusable_register_fifo, fifo_size):
        self.writeReg = Reg(index=self.instrType.rs1, value=random.getrandbits(32))
        try:
            self.writeReg = Reg(index=self.instrType.rs2, value=random.getrandbits(32))
        except AttributeError as e:
            pass
        self.resultReg = Reg(index=self.instrType.rd, value=0xdeadbeef)
        unusable_register_fifo.append(self.instrType.rd)
        if len(unusable_register_fifo) > fifo_size:
            unusable_register_fifo.pop(0)

    def clone(self):
        new :SetupALUInstructionTesting = SetupALUInstructionTesting(self.instrType)
        for r in self.writeReg:
            new.writeReg = Reg(r.index, r.val)
        new.resultReg = Reg(self.resultReg.index, self.resultReg.val)
        return new
    
    def setupSystemForInstruction(self, reg :RegisterBackdoorAgent, mem :SimpleMemAgent):
        for r in self.writeReg:
            reg.write_reg(r.index, r.val)

    def sampleInput(self, reg :RegisterBackdoorAgent, mem :SimpleMemAgent):
        if hasattr(self.instrType, "rs1"):
            val = reg.read_reg(self.instrType.rs1)
            self.writeReg = Reg(index=self.instrType.rs1, value=val)
        if hasattr(self.instrType, "rs2"):
            val = reg.read_reg(self.instrType.rs2)
            self.writeReg = Reg(index=self.instrType.rs2, value=val)
    
    def sampleOutput(self, reg: RegisterBackdoorAgent, mem: SimpleMemAgent):
        if hasattr(self.instrType, "rd"):
            val = reg.read_reg(self.instrType.rd)
            self.resultReg = Reg(index=self.instrType.rd, value=val)
        
    
    def __eq__(self, other) -> bool:
        b = self.resultReg == other.resultReg
        if len(self.writeReg) == len(other.writeReg):
            for i in range(len(self.writeReg)):
                b = b and (self.writeReg[i] == other.writeReg[i])
        else:
            b = False
        return b
    
    def __str__(self) -> str:
        s = ""
        for r in self.writeReg:
            s += f" {r.index} = 0x{r.val:08X}"
        s += f" {self.resultReg.index} = 0x{self.resultReg.val:08X}"
        return s
        


    
    @property
    def writeReg(self):
        return self.__writeReg
    
    @writeReg.setter 
    def writeReg(self, val :Reg):
        try:
            self.__writeReg.append(val)
        except AttributeError:
            self.__writeReg = [val]