from pyuvm import *
from env.enum import HTRANS_TYPE
from env.reg_backdoor_agent import RegisterBackdoorAgent
from env.clk_agent import ClockAgent
from env.mem_agent import SimpleMemAgent
from cocotb.triggers import RisingEdge, FallingEdge
from sequence.riscv_instruction_seq_item import RiscVInstructionSeqItem
import random
import math

        
class Driver(uvm_driver):
    def __init__(self, name, parent):
        super().__init__(name, parent)
        self.dut = cocotb.top
        self.reg :RegisterBackdoorAgent = None 
        self.mem :SimpleMemAgent = None
        self.clk :ClockAgent = None

    def connect_phase(self):
        if self.reg is None:
            raise TypeError(f"Register agent not send to {self.get_name()}")
        if self.mem is None:
            raise TypeError(f"Memory agent not send to {self.get_name()}")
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
            tr :RiscVInstructionSeqItem = await self.seq_item_port.get_next_item()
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

            tr.instrTesting.setupSystemForInstruction(self.reg, self.mem)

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
