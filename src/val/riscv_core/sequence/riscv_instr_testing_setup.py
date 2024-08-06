from abc import ABC, abstractmethod
from sequence.riscv_instruction_base import RiscVInstruction
from sequence.riscv_instruction_seq_item import RiscVInstructionSeqItem
from env.reg_backdoor_agent import RegisterBackdoorAgent
from env.mem_agent import SimpleMemAgent
import random


class Reg:
    def __init__(self, index, value) -> None:
        self.__index = 0
        self.__val = 0
        self.index = index
        self.val = value
    
    def __eq__(self, other) -> bool:
        return (self.index == other.index) and (self.val == other.val)

    @property
    def index(self):
        return self.__index
    
    @index.setter
    def index(self, i):
        if i < 32 and i >= 0:
            self.__index = i
        else:
            self.__index = 0

    @property
    def val(self):
        return self.__val
    
    @val.setter
    def val(self, i :int):
        if i < 2**32 and i >= 0:
            self.__val = i
        else:
            self.__val = i & (2**32 - 1)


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


    def randomize(self):
        self.writeReg = Reg(index=self.rv_instr.rs1, value=random.getrandbits(32))
        try:
            self.writeReg = Reg(index=self.rv_instr.rs2, value=random.getrandbits(32))
        except AttributeError as e:
            pass
        self.resultReg = Reg(index=self.rv_instr.rd, value=0xdeadbeef)
        RiscVInstructionSeqItem.unusable_register_fifo.append(self.rv_instr.rd)
        if len(RiscVInstructionSeqItem.unusable_register_fifo) > RiscVInstructionSeqItem.fifo_size:
            RiscVInstructionSeqItem.unusable_register_fifo.pop(0)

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
            val = self.reg.read_reg(self.instrType.rs1)
            self.writeReg = Reg(index=self.instrType.rs1, value=val)
        if hasattr(self.instrType, "rs2"):
            val = self.reg.read_reg(self.instrType.rs2)
            self.writeReg = Reg(index=self.instrType.rs2, value=val)
    
    def sampleOutput(self, reg: RegisterBackdoorAgent, mem: SimpleMemAgent):
        if hasattr(self.instrType, "rd"):
            val = self.reg.read_reg(self.instrType.rd)
            self.resultReg = Reg(index=self.instrType.rd, value=val)
        
    
    def __eq__(self, other) -> bool:
        b = self.resultReg == other.resultReg
        if len(self.writeReg) == other.writeReg:
            for i in range(self.writeReg):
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