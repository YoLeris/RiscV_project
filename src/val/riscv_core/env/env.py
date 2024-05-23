from pyuvm import *
from env.scoreboard import Scoreboard
from env.clk_agent import ClockAgent
from cocotb.triggers import RisingEdge, FallingEdge
from env.reg_backdoor_agent import RegisterBackdoorAgent
from sequence.riscv_instruction_seq_item import RiscVInstructionSeqItem
from env.monitor import Monitor
from env.enum import HTRANS_TYPE
from env.ahb_assertion import AhbAssertion
import enum
import random
import math


#TODO Add a class working as an interface to make writing to signal more easy/portable
#TODO Add the top level file and set it up automatically
class Coverage(uvm_subscriber):

    def end_of_elaboration_phase(self):
        self.cvg = set()

    def write(self, cmd):
        tr :SeqItem = cmd
        # self.cvg.add(tr.operation)    #TODO Change the coverage method

    def check_phase(self):
        pass        #TODO Change the checking method
        # if len(set(AluOps) - self.cvg) > 0:
        #     self.logger.error(f"Functional coverage error. "
        #                       f"Missed: {set(AluOps)-self.cvg}")

        
class Driver(uvm_driver):
    def __init__(self, name, parent):
        super().__init__(name, parent)
        self.dut = cocotb.top
        self.reg :RegisterBackdoorAgent = None 
        self.clk :ClockAgent = None

    def connect_phase(self):
        if self.reg is None:
            raise TypeError(f"Register agent not send to {self.get_name()}")
        if self.clk is None:
            raise TypeError(f"Clock agent not send to {self.get_name()}")
        return super().connect_phase()
    
    async def WaitInstrReadReq(self):
        htrans = self.dut.i_bus_htrans.value
        hwrite = self.dut.i_bus_hwrite.value
        hready = self.dut.i_bus_hready.value
        self.logger.debug(f"Entering WaitInstrReadReq")
        while (HTRANS_TYPE.NONSEQUENTIAL != htrans) or (hwrite != 0) or (hready == 0):
            await self.clk.WaitOutputSamplingTime()
            htrans = self.dut.i_bus_htrans.value
            hwrite = self.dut.i_bus_hwrite.value
            hready = self.dut.i_bus_hready.value
        self.logger.debug(f"Exiting WaitInstrReadReq")


    async def run_phase(self):
        self.dut.new_pc_addr.value = 0
        self.dut.load_pc.value = 0
        await FallingEdge(self.dut.rst)
        # self.dut.i_bus_hready.value = 1
        while True:
            tr = await self.seq_item_port.get_next_item()
            self.logger.debug(f"Transaction received : {tr}")

            # Wait for read request from the RISC
            await self.WaitInstrReadReq()
            haddr = self.dut.i_bus_haddr.value
            hsize = self.dut.i_bus_hsize.value
            hwdata = self.dut.i_bus_hwdata.value
            hwstrb = self.dut.i_bus_hwstrb.value
            assert hsize == 2
            # Wait for correct signals to send transaction
            await self.clk.WaitDrivingTime()
            if random.random() > 0.8:
                self.dut.i_bus_hreadyout.value = 0
                clkCycleDelay = math.floor(random.normalvariate(0, 2))
                clkCycleDelay = 1 + clkCycleDelay if clkCycleDelay > 0 else 1
                self.logger.info(f"Adding {clkCycleDelay} clock cycle delay before sending the response")
                for _ in range(clkCycleDelay):
                    await self.clk.WaitDrivingTime()

            for r in tr.writeReg:
                self.reg.write_reg(r.index, r.val)

            self.logger.debug(f"Sent instruction: {tr.rv_instr}")
            self.dut.i_bus_hresp.value = 0
            self.dut.i_bus_hreadyout.value = 1
            self.dut.i_bus_hrdata.value = tr.rv_instr.instruction_value
            # self.dut.instr_fetch_value.value = tr.rv_instr.instruction_value
            # self.dut.instr_fetch_valid.value = 1

            # Pull down hready 
            await RisingEdge(self.clk.clk_vif.getClockSignal())
            self.dut.i_bus_hreadyout.value = 0
            # self.dut.instr_fetch_valid.value = 0

            self.seq_item_port.item_done()    

class Env(uvm_env):
    def __init__(self, name, parent, nb_instruction_expected=0):
        super().__init__(name, parent)
        self.nb_instruction_expected = nb_instruction_expected

    def build_phase(self):
        self.mon = Monitor("mon", self)
        self.scoreboard = Scoreboard("scoreboard", self, nb_instruction_expected=self.nb_instruction_expected)
        self.coverage = Coverage("coverage", self)
        self.driver = Driver("driver", self)
        self.seqr = uvm_sequencer("seqr", self)
        ConfigDB().set(None, "*", "SEQR", self.seqr)
        self.clk_agent = ClockAgent("clk_agent", self, 10)
        self.reg_agent = RegisterBackdoorAgent("reg_agent", self, cocotb.top.rv_core.bank_register)
        self.reg_agent.clk_agent = self.clk_agent
        self.driver.clk = self.clk_agent
        self.driver.reg = self.reg_agent
        self.mon.clk = self.clk_agent
        self.mon.reg = self.reg_agent
        self.ibus_assertion = AhbAssertion("i_bus_assertion", self, cocotb.top.i_bus)

    def connect_phase(self):
        self.mon.ap.connect(self.scoreboard.tr_export)
        self.driver.seq_item_port.connect(self.seqr.seq_item_export)
        