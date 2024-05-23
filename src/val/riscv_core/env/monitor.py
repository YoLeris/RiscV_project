from pyuvm import *
from .clk_agent import ClockAgent
from cocotb.triggers import RisingEdge, FallingEdge
from env.reg_backdoor_agent import RegisterBackdoorAgent
from env.enum import HTRANS_TYPE
from sequence.riscv_instruction_r import R_typeRiscVInstruction
from sequence.riscv_instruction_i import I_typeRiscVInstruction, I_SHIFT_typeRiscVInstruction
from sequence.riscv_instruction_base import RiscVInstruction
from sequence.riscv_instruction_seq_item import available_riscv_instr
from sequence.riscv_instruction_seq_item import RiscVInstructionSeqItem, Reg



def getOpcode(instr :int):
    return instr & 0x7f
def getFunct3(instr :int):
    return (instr & 0x7000) >> 12
def getFunct7(instr :int):
    return (instr & 0xfe000000) >> 25

instrDict = {"funct": getOpcode}


def setInstrDict():
    for instr in available_riscv_instr:
        print(instr)
        i = instr()
        if isinstance(i,R_typeRiscVInstruction):
            # print(f"{instr} is an r type")
            try:
                instrDict[i.opcode][i.funct3][i.funct7] = instr
            except KeyError:
                if not i.opcode in instrDict:
                    instrDict[i.opcode] = {"funct": getFunct3}
                
                if not i.funct3 in instrDict[i.opcode]:
                    instrDict[i.opcode][i.funct3] = {"funct": getFunct7}
                instrDict[i.opcode][i.funct3][i.funct7] = instr
        elif isinstance(i, I_SHIFT_typeRiscVInstruction):
            # print(f"{instr} is an r type")
            try:
                instrDict[i.opcode][i.funct3][i.imm7] = instr
            except KeyError:
                if not i.opcode in instrDict:
                    instrDict[i.opcode] = {"funct": getFunct3}
                
                if not i.funct3 in instrDict[i.opcode]:
                    instrDict[i.opcode][i.funct3] = {"funct": getFunct7}
                instrDict[i.opcode][i.funct3][i.imm7] = instr
            except TypeError as e:
                print(instrDict)
                print(instr)
                raise e
        elif isinstance(i, I_typeRiscVInstruction):
            try:
                instrDict[i.opcode][i.funct3] = instr
            except KeyError:
                if not i.opcode in instrDict:
                    instrDict[i.opcode] = {"funct": getFunct3}
                instrDict[i.opcode][i.funct3] = instr




def findInstructionClass(instr :int):
    oldDict = instrDict
    while 1:
        try:
            # print("Access to oldDict function")
            newIndex = oldDict["funct"](instr)
            newDict = oldDict[newIndex]
        except KeyError:
            raise ValueError(f"Invalid instruction received with index {newIndex:0b} {instr}")
        except TypeError:
            raise TypeError(f"{oldDict}")
        # print(f'newDict {newDict}')
        if isinstance(newDict, type):
            return newDict
        oldDict = newDict


class Monitor(uvm_component):
    def __init__(self, name, parent):
        super().__init__(name, parent)
        self.dut = cocotb.top
        self.reg :RegisterBackdoorAgent = None 
        self.clk :ClockAgent = None
        self.__first_hready = True
        setInstrDict()
        # print(instrDict)

    def build_phase(self):
        self.ap = uvm_analysis_port("ap", self)

    def connect_phase(self):
        if self.reg is None:
            raise TypeError(f"Register agent not send to {self.get_name()}")
        if self.clk is None:
            raise TypeError(f"Clock agent not send to {self.get_name()}")
        return super().connect_phase()
    
    async def sampleInstruction(self):
        self.logger.debug("Starting function sampleInstruction")
        addr = int(self.dut.i_bus_haddr.value)
        await self.clk.WaitInputSamplingTime()
        # TODO Make it possible to detect incorrect read (hresp == 1)
        while self.dut.i_bus_hreadyout.value == 0: # and (self.dut.i_bus_hresp.value == 0):
            await self.clk.WaitInputSamplingTime()
        # if self.__first_hready:
        #     self.__first_hready = False
        #     return
        instrVal = self.dut.i_bus_hrdata.value
        instrClass = findInstructionClass(instrVal)
        instr = instrClass()
        instr.instruction_value = instrVal
        tr = RiscVInstructionSeqItem("mon_tr", instr)
        tr.addr = addr
        if hasattr(instr, "rs1"):
            val = self.reg.read_reg(instr.rs1)
            tr.writeReg = Reg(index=instr.rs1, value=val)
        if hasattr(instr, "rs2"):
            val = self.reg.read_reg(instr.rs2)
            tr.writeReg = Reg(index=instr.rs2, value=val)
        await self.clk.WaitClockCycle(2)
        await self.clk.WaitOutputSamplingTime()
        if hasattr(instr, "rd"):
            val = self.reg.read_reg(instr.rd)
            tr.resultReg = Reg(index=instr.rd, value=val)

        self.ap.write(tr)
        self.logger.info(f"Transaction sampled : {tr}")

    async def run_phase(self):
        while True:
            await self.clk.WaitInputSamplingTime()
            hready = self.dut.i_bus_hready.value
            # await self.clk.WaitOutputSamplingTime()
            htrans = self.dut.i_bus_htrans
            self.logger.debug(f"hready = {hready} htrans = {htrans}")
            if hready == 1 and htrans == HTRANS_TYPE.NONSEQUENTIAL:
                cocotb.start_soon(self.sampleInstruction())
            
        