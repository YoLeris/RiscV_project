from pyuvm import *
import random
from sequence.riscv_instruction_base import RiscVInstruction
from sequence.riscv_instruction_r import ADD, SUB, SLL, SRL, SRA, AND, OR, XOR
from sequence.riscv_instruction_i import ADDI, XORI, ORI, ANDI, SLLI, SRLI, SRAI
import collections
import copy
import queue


available_riscv_instr = (ADD, SUB, SLL, SRL, SRA, AND, OR, XOR, ADDI, XORI, ORI, ANDI, SLLI, SRLI, SRAI)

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


class RiscVInstructionSeqItem(uvm_sequence_item):
    unusable_register_fifo = []
    fifo_size = 3

    def __init__(self, name, instr :RiscVInstruction = AND()):
        super().__init__(name)
        self.rv_instr :RiscVInstruction = instr
        self.__writeReg :list = None
        self.resultReg :Reg = None
        self.addr :int = 0
    
    def randomize(self, use_queue=True):
        # self.rv_instr = random.choice(list(InstrName))
        self.rv_instr.randomize(rd_reg_to_avoid=RiscVInstructionSeqItem.unusable_register_fifo if use_queue else None)
        self.writeReg = Reg(index=self.rv_instr.rs1, value=random.getrandbits(32))
        try:
            self.writeReg = Reg(index=self.rv_instr.rs2, value=random.getrandbits(32))
        except AttributeError as e:
            pass
        self.resultReg = Reg(index=self.rv_instr.rd, value=0xdeadbeef)
        RiscVInstructionSeqItem.unusable_register_fifo.append(self.rv_instr.rd)
        if len(RiscVInstructionSeqItem.unusable_register_fifo) > RiscVInstructionSeqItem.fifo_size:
            RiscVInstructionSeqItem.unusable_register_fifo.pop(0)

    
    def __repr__(self) -> str:
        s = f"RiscVInstructionSeqItem({self.name}, {self.rv_instr.__repr__()})"
        return s
    
    def __eq__(self, other):
        b = (other.rv_instr == self.rv_instr) and (self.resultReg == other.resultReg)
        if len(self.writeReg) == other.writeReg:
            for i in range(self.writeReg):
                b = b and (self.writeReg[i] == other.writeReg[i])
        return b

    def __str__(self):
        s = f"{self.get_name()} : @{self.addr} {self.rv_instr}"
        for r in self.writeReg:
            s += f" {r.index} = 0x{r.val:08X}"
        s += f" {self.resultReg.index} = 0x{self.resultReg.val:08X}"
        return s
    
    def clone(self):
        new :RiscVInstructionSeqItem= RiscVInstructionSeqItem(self.get_name(), self.rv_instr)
        new.copy(self)
        for r in self.writeReg:
            new.writeReg = Reg(r.index, r.val)
        new.resultReg = Reg(self.resultReg.index, self.resultReg.val)
        return new
    
    @property
    def writeReg(self):
        return self.__writeReg
    
    @writeReg.setter 
    def writeReg(self, val :Reg):
        try:
            self.__writeReg.append(val)
        except AttributeError:
            self.__writeReg = [val]
    