from pyuvm import *
from common.agents.clk_agent import ClockAgent
from cocotb.triggers import RisingEdge, FallingEdge
from env.reg_backdoor_agent import RegisterBackdoorAgent
from env.mem_agent import SimpleMemAgent
from common.enum.ahb_enum import HTRANS_TYPE
from sequence.riscv_instruction_r import R_typeRiscVInstruction
from sequence.riscv_instruction_i import I_typeRiscVInstruction, I_SHIFT_typeRiscVInstruction
from sequence.riscv_instruction_s import S_typeRiscVInstruction
from sequence.riscv_instruction_j import J_typeRiscVInstruction
from sequence.riscv_instruction_u import U_typeRiscVInstruction
from sequence.riscv_instruction_b import B_typeRiscVInstruction
from sequence.riscv_instruction_base import RiscVInstruction
from sequence.riscv_instruction_seq_item import available_RVinstr
from sequence.riscv_instruction_seq_item import RiscVInstructionSeqItem



def getOpcode(instr :int):
    return instr & 0x7f
def getFunct3(instr :int):
    return (instr & 0x7000) >> 12
def getFunct7(instr :int):
    return (instr & 0xfe000000) >> 25

instrDict = {"funct": getOpcode}


def setInstrDict():
    for instr in available_RVinstr:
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
        elif isinstance(i, I_typeRiscVInstruction) or isinstance(i, S_typeRiscVInstruction) or isinstance(i, B_typeRiscVInstruction):
            try:
                instrDict[i.opcode][i.funct3] = instr
            except KeyError:
                if not i.opcode in instrDict:
                    instrDict[i.opcode] = {"funct": getFunct3}
                instrDict[i.opcode][i.funct3] = instr
        elif isinstance(i, J_typeRiscVInstruction) or isinstance(i, U_typeRiscVInstruction):
            instrDict[i.opcode] = instr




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
        self.mem :SimpleMemAgent = None
        self.clk :ClockAgent = None
        self.__first_hready = True
        setInstrDict()
        # print(instrDict)

    def build_phase(self):
        self.ap = uvm_analysis_port("ap", self)
        # self.set_logging_level_hier(DEBUG)

    def connect_phase(self):
        if self.reg is None:
            raise TypeError(f"Register agent not send to {self.get_name()}")
        if self.mem is None:
            raise TypeError(f"Memory agent not send to {self.get_name()}")
        if self.clk is None:
            raise TypeError(f"Clock agent not send to {self.get_name()}")
        return super().connect_phase()
    
    async def sampleInstruction(self, addr):
        next_addr = []
        self.logger.debug(f"Starting function sampleInstruction({addr})")
        await self.clk.WaitInputSamplingTime()
        # addr = int(self.dut.i_bus_haddr.value)
        # # TODO Make it possible to detect incorrect read (hresp == 1)
        while self.dut.i_bus_hreadyout.value == 0: # and (self.dut.i_bus_hresp.value == 0):
            await self.clk.WaitInputSamplingTime()
        self.logger.debug(f"sampleInstruction({addr}) : End of data phase detected")
        # if self.__first_hready:
        #     self.__first_hready = False
        #     return
        instrVal = self.dut.i_bus_hrdata.value
        instrClass = findInstructionClass(instrVal)
        instr = instrClass()
        instr.instruction_value = int(instrVal)
        self.logger.debug(f"sampleInstruction({addr}) : Instruction detected : {instr}")
        tr :RiscVInstructionSeqItem = RiscVInstructionSeqItem("mon_tr", instr)
        tr.addr = addr
        tr.instrTesting.sampleInput(self.reg, self.mem)
        # await self.clk.WaitOutputSamplingTime()
        # Address of the next instruction (instruction being fetch while the current one is decode)
        next_addr.append(int(self.dut.i_bus_haddr.value))
        # Wait for output of the decode stage
        await self.clk.WaitOutputSamplingTime()
        next_addr.append(int(self.dut.i_bus_haddr.value))
        # Wait for output of the execute stage
        await self.clk.WaitOutputSamplingTime()
        next_addr.append(int(self.dut.i_bus_haddr.value))
        # await self.clk.WaitClockCycle(2)
        # Wait for output of the register/writeback stage
        await self.clk.WaitOutputSamplingTime()
        tr.instrTesting.sampleOutput(self.reg, self.mem, next_addr)
        self.logger.debug(f"sampleInstruction({addr}) : {next_addr}")

        self.ap.write(tr)
        self.logger.info(f"sampleInstruction({addr}) : Transaction sampled : {tr}")

    async def run_phase(self):
        # self.set_logging_level_hier(DEBUG)
        await self.clk.WaitOutputSamplingTime()
        self.logger.debug("after WaitOutputSamplingTime")
        htrans = self.dut.i_bus_htrans.value
        while htrans != HTRANS_TYPE.NONSEQUENTIAL:
            await self.clk.WaitOutputSamplingTime()
            self.logger.debug("after WaitOutputSamplingTime")
            htrans = self.dut.i_bus_htrans.value
        haddr = int(self.dut.i_bus_haddr.value)
        cocotb.start_soon(self.sampleInstruction(haddr))

        while True:
            await self.clk.WaitOutputSamplingTime()
            self.logger.debug("after WaitOutputSamplingTime")
            haddr = int(self.dut.i_bus_haddr.value)
            htrans = self.dut.i_bus_htrans
            await self.clk.WaitInputSamplingTime()
            hreadyout = self.dut.i_bus_hreadyout.value
            self.logger.debug(f"hreadyout = {hreadyout} htrans = {htrans}")
            # Monitor does not care about hready as the risc will always map it to the hreadyout value.
            if hreadyout == 1 and htrans == HTRANS_TYPE.NONSEQUENTIAL:
                cocotb.start_soon(self.sampleInstruction(haddr))
            
        