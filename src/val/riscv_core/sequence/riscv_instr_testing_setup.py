from abc import ABC, abstractmethod, abstractproperty
from sequence.riscv_instruction_base import RiscVInstruction
from sequence.riscv_instruction_r import R_typeRiscVInstruction
from sequence.riscv_instruction_i import I_typeRiscVInstruction
from env.reg_backdoor_agent import RegisterBackdoorAgent
from env.mem_agent import SimpleMemAgent
from env.constants import RISCV_LENGTH, SYSTEM_MEM_ADDR, MEM_ADDR_SIZE
import random
from cocotb.types import LogicArray, Logic
from cocotb.types.range import Range

from env.Reg import Reg
from env.alu_pkg import AluOps
from env.alu_pkg import alu_prediction, AluSeqItem


def getAluOps(instr :RiscVInstruction)-> AluOps:
    match instr.name:
        case "ADD":
            return AluOps.ADD
        case "SUB":
            return AluOps.SUB
        case "SLL":
            return AluOps.SLL
        case "SRL":
            return AluOps.SRL
        case "SRA":
            return AluOps.SRA
        case "AND":
            return AluOps.AND
        case "OR":
            return AluOps.OR
        case "XOR":
            return AluOps.XOR
        case "ADDI":
            return AluOps.ADD
        case "XORI":
            return AluOps.XOR
        case "ORI":
            return AluOps.OR
        case "ANDI":
            return AluOps.AND
        case "SLLI":
            return AluOps.SLL
        case "SRLI":
            return AluOps.SRL
        case "SRAI":
            return AluOps.SRA
        case "SLT":
            return AluOps.SLT
        case "SLTI":
            return AluOps.SLT
        case "SLTU":
            return AluOps.SLTU
        case "SLTIU":
            return AluOps.SLTU
    return AluOps.ADD
    
def convertLogicArrayToSignedInt(val :LogicArray):
    if val[31] == Logic('1'):
        val = LogicArray(val[31:0].integer - 1, Range(31, 'downto', 0))
        val = ~val
        return - int(val[31:0].integer)
    return int(val[31:0].integer)


class SetupRISCVInstructionTesting(ABC):
    def __init__(self, instrType :RiscVInstruction) -> None:
        self.instrType :RiscVInstruction = instrType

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
    def sampleOutput(self, reg :RegisterBackdoorAgent, mem :SimpleMemAgent, pcAddr :list = None):
        pass

    @abstractmethod
    def predictOutput(self, addr :int = None):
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
    
    @property
    @abstractmethod
    def incorrectOutput(self):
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
    
    def sampleOutput(self, reg: RegisterBackdoorAgent, mem: SimpleMemAgent, pcAddr :list = None):
        if hasattr(self.instrType, "rd"):
            val = reg.read_reg(self.instrType.rd)
            self.resultReg = Reg(index=self.instrType.rd, value=val)
    
    def predictOutput(self, addr :int = None):
        word_a = int(self.writeReg[0].val)
        if isinstance(self.instrType, R_typeRiscVInstruction):
            word_b = int(self.writeReg[1].val)
        if isinstance(self.instrType, I_typeRiscVInstruction):
            if (self.instrType.imm & 0x800) == 0x800:     #Immediate are always sign extended
                word_b = self.instrType.imm | 0xfffff000
            else:
                word_b = self.instrType.imm
        temp_tr :AluSeqItem = AluSeqItem("temp_tr", word_a, word_b, getAluOps(self.instrType))
        self.resultReg.index = self.instrType.rd
        self.resultReg.val = alu_prediction(temp_tr) if self.resultReg.index else 0

        
    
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

    @property
    def incorrectOutput(self):
        return f"0x{self.resultReg.val:08X}"
    
class SetupLUIInstructionTesting(SetupRISCVInstructionTesting):

    def __init__(self, instrType: RiscVInstruction) -> None:
        super().__init__(instrType)
        self.resultReg :Reg = None

    def randomize(self, unusable_register_fifo, fifo_size):
        self.resultReg = Reg(index=self.instrType.rd, value=0xdeadbeef)
        unusable_register_fifo.append(self.instrType.rd)
        if len(unusable_register_fifo) > fifo_size:
            unusable_register_fifo.pop(0)

    def clone(self):
        new :SetupLUIInstructionTesting = SetupLUIInstructionTesting(self.instrType)
        new.resultReg = Reg(self.resultReg.index, self.resultReg.val)
        return new
    
    def setupSystemForInstruction(self, reg :RegisterBackdoorAgent, mem :SimpleMemAgent):
        pass

    def sampleInput(self, reg :RegisterBackdoorAgent, mem :SimpleMemAgent):
        pass
    
    def sampleOutput(self, reg: RegisterBackdoorAgent, mem: SimpleMemAgent, pcAddr :list = None):
        val = reg.read_reg(self.instrType.rd)
        self.resultReg = Reg(index=self.instrType.rd, value=val)
    
    def predictOutput(self, addr :int = None):
        self.resultReg.index = self.instrType.rd
        self.resultReg.val = self.instrType.imm if self.instrType.rd else 0        
    
    def __eq__(self, other) -> bool:
        return self.resultReg == other.resultReg
    
    def __str__(self) -> str:
        return f" {self.resultReg.index} = 0x{self.resultReg.val:08X}"

    @property
    def incorrectOutput(self):
        return f"0x{self.resultReg.val:08X}"
    
class SetupAUIPCInstructionTesting(SetupRISCVInstructionTesting):

    def __init__(self, instrType: RiscVInstruction) -> None:
        super().__init__(instrType)
        self.resultReg :Reg = None

    def randomize(self, unusable_register_fifo, fifo_size):
        self.resultReg = Reg(index=self.instrType.rd, value=0xdeadbeef)
        unusable_register_fifo.append(self.instrType.rd)
        if len(unusable_register_fifo) > fifo_size:
            unusable_register_fifo.pop(0)

    def clone(self):
        new :SetupAUIPCInstructionTesting = SetupAUIPCInstructionTesting(self.instrType)
        new.resultReg = Reg(self.resultReg.index, self.resultReg.val)
        return new
    
    def setupSystemForInstruction(self, reg :RegisterBackdoorAgent, mem :SimpleMemAgent):
        pass

    def sampleInput(self, reg :RegisterBackdoorAgent, mem :SimpleMemAgent):
        pass
    
    def sampleOutput(self, reg: RegisterBackdoorAgent, mem: SimpleMemAgent, pcAddr :list = None):
        val = reg.read_reg(self.instrType.rd)
        self.resultReg = Reg(index=self.instrType.rd, value=val)
    
    def predictOutput(self, addr :int = None):
        self.resultReg.index = self.instrType.rd
        print(f"predictOutput address {addr}")
        self.resultReg.val = (self.instrType.imm + addr) if self.instrType.rd else 0        
    
    def __eq__(self, other) -> bool:
        return self.resultReg == other.resultReg
    
    def __str__(self) -> str:
        return f" {self.resultReg.index} = 0x{self.resultReg.val:08X}"

    @property
    def incorrectOutput(self):
        return f"0x{self.resultReg.val:08X}"
    

class SetupLoadInstructionTesting(SetupRISCVInstructionTesting):

    def __init__(self, instrType: RiscVInstruction) -> None:
        super().__init__(instrType)
        if self.instrType.opcode != 0b0000011:
            raise ValueError(f"Instruction opcode ({self.instrType.opcode:07b}) is not compatible with load instruction")
        self.addr :int = None
        self.addrReg :Reg = None
        self.wordReg :Reg = None
        self.wordMem :int = None
        self.addrImm :int = None
        global SYSTEM_MEM_ADDR
        self.memAddrType : MEM_ADDR_SIZE = SYSTEM_MEM_ADDR
    
    #TODO add a secure way to change address


    def randomize(self, unusable_register_fifo, fifo_size):
        # Setup word in rd (output) register
        self.wordReg = Reg(index=self.instrType.rd, value=0xdeadbeef)
        # Setup word in Memory that will be written to the register
        self.wordMem = random.getrandbits(32)
        # Setup address to write to in the memory 
        self.addr = random.getrandbits(32) & self.sysAlignmentMask   #TODO Modify to allow unaligned address
        self.addrImm = self.instrType.imm
        addrImm = self.addrImm
        if addrImm & (1 << 11):
            addrImm = (~((1<<12) - 1)) | self.addrImm 
        self.addrReg = Reg(index=self.instrType.rs1, value=(self.addr - addrImm) & ((1 << 32) - 1))
        print(f"Immediate : 0x{self.addrImm:03X} = {addrImm} / Register : 0x{self.addrReg.val:08X} / Address : 0x{self.addr:08X}")
        unusable_register_fifo.append(self.instrType.rd)
        if len(unusable_register_fifo) > fifo_size:
            unusable_register_fifo.pop(0)

    def clone(self):
        new :SetupLoadInstructionTesting = SetupLoadInstructionTesting(self.instrType)
        new.addr = self.addr 
        new.addrImm = self.addrImm
        new.wordMem = self.wordMem
        new.addrReg = Reg(index=self.addrReg.index, value=self.addrReg.val)
        new.wordReg = Reg(index=self.wordReg.index, value=self.wordReg.val)
        return new
    
    def setupSystemForInstruction(self, reg :RegisterBackdoorAgent, mem :SimpleMemAgent):
        # Writing full word, prediction take care of correct guess
        mem.WriteMemWord(self.addr, self.wordMem, 0xf)
        reg.write_reg(self.addrReg.index, self.addrReg.val)
        if self.instrType.rs1 != self.instrType.rd:
            reg.write_reg(self.wordReg.index, self.wordReg.val)

    def sampleInput(self, reg :RegisterBackdoorAgent, mem :SimpleMemAgent):
        val = reg.read_reg(self.instrType.rs1)
        self.addrReg = Reg(index=self.instrType.rs1, value=val)
        self.addrImm = self.instrType.imm
        addrImm = self.addrImm
        if addrImm & (1 << 11):
            addrImm = (~((1<<12) - 1)) | self.addrImm
        self.addr = (self.addrReg.val + addrImm) & ((1 << 32) - 1)
        print(f"Address sampled : @0x{self.addr:08X} ({self.addrReg} + {self.addrImm})")
        self.wordMem = mem.ReadMemWord(self.addr)
    
    def sampleOutput(self, reg: RegisterBackdoorAgent, mem: SimpleMemAgent, pcAddr :list = None):
        ind = self.instrType.rd 
        val = reg.read_reg(ind)
        self.wordReg = Reg(index=ind, value=val)
    
    def predictOutput(self, addr :int = None):
        self.wordReg.index = self.instrType.rd
        self.wordReg.val = self.wordMem & self.strobe if self.wordReg.index else 0
        # print(f"funct3 {self.instrType.funct3}")
        if (self.instrType.funct3 & 4) == 0: # Signed load
            # print(f"Signed operation. mask {2**(8*(2**self.instrNumBytes) - 1)}")
            if self.wordReg.val & 2**(8*(2**self.instrNumBytes) - 1): # MSB set to 1
                # print(f"strobe = {self.strobe}, ~strobe ={~self.strobe}, mask = {(2**32-1 if self.memAddrType == MEM_ADDR_SIZE.SYS32B else 2**64-1)}")
                self.wordReg.val |= ~self.strobe & (2**32-1 if self.memAddrType == MEM_ADDR_SIZE.SYS32B else 2**64-1)
        # match(self.instrType.name):
        #     case 'LW':
        #         self.wordReg.val = self.wordMem & self.strobe
        #     case 'LHU':
        #         self.wordReg.val = self.wordMem & (self. << )    #TODO improve with upper half word access
        #     case 'LBU':
        #         self.wordReg.val = self.wordMem & 0xff    #TODO improve with other bytes access
        
    @property
    def incorrectOutput(self):
        return f"{self.wordReg}"
    
    @property
    def instrNumBytes(self):
        return self.instrType.funct3 & 3

    @property
    def addrAlignmentMask(self):
        # return ~3   # TODO modify for alignment check
        byteAlignment = self.instrNumBytes
        return ~(2**byteAlignment-1)
    
    @property
    def sysAlignmentMask(self):
        # return ~3   # TODO modify for alignment check
        byteAlignment = 3 if self.memAddrType == MEM_ADDR_SIZE.SYS64B else 2
        return ~(2**byteAlignment-1)
    
    @property
    def strobe(self):
        return 2**(8*(2**self.instrNumBytes)) - 1
    
    @property
    def byteOffset(self):
        return self.addr & self.instrNumBytes
    

    def __eq__(self, other) -> bool:
        b = (self.addr == other.addr) and (self.addrReg == other.addrReg) and (self.addrImm == other.addrImm) and (self.wordMem == other.wordMem) and (self.wordReg == other.wordReg)
        return b
    
    def __str__(self) -> str:
        s = f"@0x{self.addr:08X} ({self.addrReg} + {self.addrImm:03X}) mem word = 0x{self.wordMem:08X} reg word {self.wordReg}"
        return s



class SetupStoreInstructionTesting(SetupRISCVInstructionTesting):

    def __init__(self, instrType: RiscVInstruction) -> None:
        super().__init__(instrType)
        if self.instrType.opcode != 0b0100011:
            raise ValueError(f"Instruction opcode ({self.instrType.opcode:07b}) is not compatible with store instruction")
        self.addr :int = None
        self.addrReg :Reg = None
        self.wordReg :Reg = None
        self.wordMem :int = None
        self.addrImm :int = None
        global SYSTEM_MEM_ADDR
        self.memAddrType : MEM_ADDR_SIZE = SYSTEM_MEM_ADDR
    
    #TODO add a secure way to change address


    def randomize(self, unusable_register_fifo, fifo_size):
        # Setup word in rd (output) register
        self.wordReg = Reg(index=self.instrType.rs2, value=random.getrandbits(32))
        # Setup word in Memory that will be written to the register
        self.wordMem = 0xdeadbeef
        # Setup address to write to in the memory 
        self.addr = random.getrandbits(32) & self.sysAlignmentMask   #TODO Modify to allow unaligned address
        self.addrImm = self.instrType.imm
        addrImm = self.addrImm
        if addrImm & (1 << 11):
            addrImm = (~((1<<12) - 1)) | self.addrImm 
        self.addrReg = Reg(index=self.instrType.rs1, value=(self.addr - addrImm) & ((1 << 32) - 1))
        unusable_register_fifo.append(self.instrType.rs2)
        if len(unusable_register_fifo) > fifo_size:
            unusable_register_fifo.pop(0)

    def clone(self):
        new :SetupStoreInstructionTesting = SetupStoreInstructionTesting(self.instrType)
        new.addr = self.addr 
        new.addrImm = self.addrImm
        new.wordMem = self.wordMem
        new.addrReg = Reg(index=self.addrReg.index, value=self.addrReg.val)
        new.wordReg = Reg(index=self.wordReg.index, value=self.wordReg.val)
        return new
    
    def setupSystemForInstruction(self, reg :RegisterBackdoorAgent, mem :SimpleMemAgent):
        # Writing full word, prediction take care of correct guess
        mem.WriteMemWord(self.addr, self.wordMem, 0xf)
        reg.write_reg(self.addrReg.index, self.addrReg.val)
        reg.write_reg(self.wordReg.index, self.wordReg.val)

    def sampleInput(self, reg :RegisterBackdoorAgent, mem :SimpleMemAgent):
        val = reg.read_reg(self.instrType.rs1)
        self.addrReg = Reg(index=self.instrType.rs1, value=val)
        self.addrImm = self.instrType.imm
        addrImm = self.addrImm
        if addrImm & (1 << 11):
            addrImm = (~((1<<12) - 1)) | self.addrImm
        self.addr = (self.addrReg.val + addrImm) & ((1 << 32) - 1)
        self.wordReg = Reg(index=self.instrType.rs2, value=reg.read_reg(self.instrType.rs2)) 
        # print(f"Type of wordReg {type(self.wordReg)}")
    
    def sampleOutput(self, reg: RegisterBackdoorAgent, mem: SimpleMemAgent, pcAddr :list = None):
        self.wordMem = mem.ReadMemWord(self.addr)
    
    def predictOutput(self, addr :int = None):
        self.wordMem = self.wordReg.val & self.strobe | self.wordMem & ~self.strobe
        
    @property
    def incorrectOutput(self):
        return f"{self.wordReg}"
    
    @property
    def instrNumBytes(self):
        return self.instrType.funct3 & 3
    
    @property
    def sysAlignmentMask(self):
        # return ~3   # TODO modify for alignment check
        byteAlignment = 3 if self.memAddrType == MEM_ADDR_SIZE.SYS64B else 2
        return ~(2**byteAlignment-1)
    
    @property
    def strobe(self):
        return 2**(8*(2**self.instrNumBytes)) - 1
    

    def __eq__(self, other) -> bool:
        b = (self.addr == other.addr) and (self.addrReg == other.addrReg) and (self.addrImm == other.addrImm) and (self.wordMem == other.wordMem) and (self.wordReg == other.wordReg)
        return b
    
    def __str__(self) -> str:
        s = f"@0x{self.addr:08X} ({self.addrReg} + {self.addrImm:03X}) mem word = 0x{self.wordMem:08X} reg word {self.wordReg}"
        return s


class SetupJumpInstructionTesting(SetupRISCVInstructionTesting):

    def __init__(self, instrType: RiscVInstruction) -> None:
        super().__init__(instrType)
        self.addrReg :Reg = None
        self.resultReg :Reg = None
        self.nextPc :int = None


    def randomize(self, unusable_register_fifo, fifo_size):
        try:
            self.addrReg = Reg(index=self.instrType.rs1, value=random.getrandbits(32))
        except AttributeError as e:
            pass
        self.resultReg = Reg(index=self.instrType.rd, value=0xdeadbeef)
        unusable_register_fifo.append(self.instrType.rd)
        if len(unusable_register_fifo) > fifo_size:
            unusable_register_fifo.pop(0)

    def clone(self):
        new :SetupJumpInstructionTesting = SetupJumpInstructionTesting(self.instrType)
        if self.addrReg is not None:
            new.addrReg = Reg(self.addrReg.index, self.addrReg.val)
        new.resultReg = Reg(self.resultReg.index, self.resultReg.val)
        return new
    
    def setupSystemForInstruction(self, reg :RegisterBackdoorAgent, mem :SimpleMemAgent):
        if self.addrReg:
            reg.write_reg(self.addrReg.index, self.addrReg.val)

    def sampleInput(self, reg :RegisterBackdoorAgent, mem :SimpleMemAgent):
        if hasattr(self.instrType, "rs1"):
            val = reg.read_reg(self.instrType.rs1)
            self.addrReg = Reg(index=self.instrType.rs1, value=val)
    
    def sampleOutput(self, reg: RegisterBackdoorAgent, mem: SimpleMemAgent, pcAddr :list = None):
        if hasattr(self.instrType, "rd"):
            val = reg.read_reg(self.instrType.rd)
            self.resultReg = Reg(index=self.instrType.rd, value=val)
            self.nextPc = pcAddr[1]
    
    def predictOutput(self, addr):
        if self.addrReg is not None:
            self.nextPc = self.addrReg.val + self.instrType.signed_extended_immediate
        else:
            self.nextPc = addr + self.instrType.signed_extended_immediate 
        self.nextPc &= (1 << 32) - 1
        if self.nextPc < 0:
            self.nextPc += 1 << 32
        print(f"immediate : {self.instrType.signed_extended_immediate:X} addr : {addr:X} next pc : {self.nextPc:X}")
        self.resultReg.index = self.instrType.rd
        self.resultReg.val = addr + 4 if self.resultReg.index else 0

        
    
    def __eq__(self, other) -> bool:
        b = self.resultReg == other.resultReg and self.nextPc == other.nextPc
        b = b and self.addrReg == other.addrReg
        return b
    
    def __str__(self) -> str:
        s = f"@0x{f'{self.nextPc:08X}' if self.nextPc is not None else 'deadbeef'}"
        if self.addrReg:
            s += f" {self.addrReg}"
        s += f" {self.resultReg}"
        return s

    @property
    def incorrectOutput(self):
        return f"0x{self.resultReg.val:08X} @0x{f'{self.nextPc:08X}' if self.nextPc is not None else 'deadbeef'}"

class SetupBranchInstructionTesting(SetupRISCVInstructionTesting):

    def __init__(self, instrType: RiscVInstruction) -> None:
        super().__init__(instrType)
        self.__writeReg :list = None
        self.nextPc :int = None


    def randomize(self, unusable_register_fifo, fifo_size):
        self.writeReg = Reg(index=self.instrType.rs1, value=random.getrandbits(32))
        # For BEQ or BNE only, make both register have the same value
        if (self.instrType.funct3 >> 1) == 0b00 and random.random() > 0.8:    
            self.writeReg = Reg(index=self.instrType.rs2, value=self.writeReg[0].val)
        else:
            self.writeReg = Reg(index=self.instrType.rs2, value=random.getrandbits(32))

    def clone(self):
        new :SetupBranchInstructionTesting = SetupBranchInstructionTesting(self.instrType)
        for r in self.writeReg:
            new.writeReg = Reg(r.index, r.val)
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
    
    def sampleOutput(self, reg: RegisterBackdoorAgent, mem: SimpleMemAgent, pcAddr :list = None):
        self.nextPc = pcAddr[1]

    def predictOutput(self, addr):
        jump = False
        rs1 = self.writeReg[0].val
        rs2 = self.writeReg[1].val
        if self.instrType.funct3 == 0b000: # BEQ
            jump = rs1 == rs2
        if self.instrType.funct3 == 0b001: # BNE
            jump = rs1 != rs2
        if self.instrType.funct3 == 0b100: # BLT
            v1 = convertLogicArrayToSignedInt(LogicArray(rs1, Range(31, 'downto', 0)))
            v2 = convertLogicArrayToSignedInt(LogicArray(rs2, Range(31, 'downto', 0)))
            jump = v1 < v2
        if self.instrType.funct3 == 0b101: # BGE
            v1 = convertLogicArrayToSignedInt(LogicArray(rs1, Range(31, 'downto', 0)))
            v2 = convertLogicArrayToSignedInt(LogicArray(rs2, Range(31, 'downto', 0)))
            jump = v1 >= v2
        if self.instrType.funct3 == 0b110: # BLTU
            jump = rs1 < rs2
        if self.instrType.funct3 == 0b111: # BGEU
            jump = rs1 >= rs2
        if jump:
            self.nextPc = addr + self.instrType.signed_extended_immediate
        else:
            self.nextPc = addr + 8 # The instruction after the branch is taken so we move to the next instruction 
        self.nextPc &= (1 << 32) - 1
        if self.nextPc < 0:
            self.nextPc += 1 << 32
        print(f"immediate : {self.instrType.signed_extended_immediate:X} addr : {addr:X} next pc : {self.nextPc:X}")
    
    def __eq__(self, other) -> bool:
        b = self.nextPc == other.nextPc
        if len(self.writeReg) == len(other.writeReg):
            for i in range(len(self.writeReg)):
                b = b and (self.writeReg[i] == other.writeReg[i])
        else:
            b = False
        return b
    
    def __str__(self) -> str:
        s = f"@0x{f'{self.nextPc:08X}' if self.nextPc is not None else 'deadbeef'}"
        for r in self.writeReg:
            s += f" {r.index} = 0x{r.val:08X}"
        return s

    @property
    def incorrectOutput(self):
        return f"@0x{f'{self.nextPc:08X}' if self.nextPc is not None else 'deadbeef'}"

    @property
    def writeReg(self):
        return self.__writeReg
    
    @writeReg.setter 
    def writeReg(self, val :Reg):
        try:
            self.__writeReg.append(val)
        except AttributeError:
            self.__writeReg = [val]