from pyuvm import *
from common.agents.clk_agent import ClockAgent
from cocotb.triggers import RisingEdge, FallingEdge, Timer
from cocotb.utils import get_sim_steps
from sequence.seq_item import SeqItem
from env.ops import HTRANS_TYPE
from common.agents.ahb_manager_agent import AHBTransfer
from common.agents.master_slave_bus import SlaveInterface

import random
import math


        
class Driver(uvm_driver):
    def __init__(self, name, parent):
        super().__init__(name, parent)
        self.dut = cocotb.top
        self.clk :ClockAgent = None
        self.trans_in_progress = 0
        self.slave_port :SlaveInterface = None

    def connect_phase(self):
        if self.clk is None:
            raise TypeError(f"Clock agent not send to {self.get_name()}")
        if self.slave_port is None:
            raise TypeError(f"Slave Interface not send to {self.get_name()}")
        return super().connect_phase()
    
    async def drive_bus_signal(self, command :SeqItem):
        self.logger.info("Start driving bus signals")
        htrans = self.dut.d_bus_htrans.value
        hwrite = self.dut.d_bus_hwrite.value
        await self.clk.WaitDrivingTime()
        if htrans in (HTRANS_TYPE.IDLE, HTRANS_TYPE.BUSY):
            self.set_hready(False)
            self.dut.d_bus_hresp.value = 0
        elif htrans == HTRANS_TYPE.NONSEQUENTIAL:
            #TODO Add delay
            if random.random() > 0.8:
                clkCycleDelay = math.floor(random.normalvariate(0, 2))
                clkCycleDelay = 1 + clkCycleDelay if clkCycleDelay > 0 else 1
                self.logger.info(f"Adding {clkCycleDelay} clock cycle delay before sending the response")
                for _ in range(clkCycleDelay):
                    await self.clk.WaitDrivingTime()
            if hwrite == 0:
                self.dut.d_bus_hrdata.value = command.tb_data
            self.dut.d_bus_hresp.value = 0 
            self.set_hready(False)
            
    async def drive_lsu_seq(self):
        command :SeqItem = await self.seq_item_port.get_next_item()
        self.logger.debug(f"Sent command: {command}")
        self.dut.address.value = command.tb_addr
        self.dut.bytes_copied.value = command.bytes
        self.dut.write_op.value = command.write_op
        self.dut.sign_extension.value = command.sign_extension
        self.dut.write_data.value = command.tb_data if command.write_op else random.getrandbits(32)
        self.dut.start_transaction.value = 1
        self.seq_item_port.item_done()
        tr :AHBTransfer = None
        tr = await self.slave_port.get()
        tr.hrdata = 0
        tr.hresp = 0
        if tr.htrans == HTRANS_TYPE.NONSEQUENTIAL:
            if tr.hwrite == 0:
                tr.hrdata = command.tb_data
        # start transaction goes low so that no more bus transfer are started.
        self.dut.start_transaction.value = 0
        await self.slave_port.put(tr)

    async def run_phase(self):
        await FallingEdge(self.dut.rst)
        while True:  
            await self.clk.WaitDrivingTime()
            cocotb.start_soon(self.drive_lsu_seq())