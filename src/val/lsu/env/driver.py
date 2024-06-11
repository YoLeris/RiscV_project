from pyuvm import *
from env.clk_agent import ClockAgent
from cocotb.triggers import RisingEdge, FallingEdge, Timer
from cocotb.utils import get_sim_steps
from sequence.seq_item import SeqItem
from env.ops import HTRANS_TYPE

import random
import math


        
class Driver(uvm_driver):
    def __init__(self, name, parent):
        super().__init__(name, parent)
        self.dut = cocotb.top
        self.clk :ClockAgent = None
        self.trans_in_progress = 0

    def connect_phase(self):
        if self.clk is None:
            raise TypeError(f"Clock agent not send to {self.get_name()}")
        return super().connect_phase()
    
    def set_hready(self, start_transaction):
        if start_transaction:
            if self.trans_in_progress == 1:
                self.dut.d_bus_hready.value = 1
        else:
            self.dut.d_bus_hready.value = 1

    async def reset_hready(self):
        await RisingEdge(self.clk.clk_vif.getClockSignal())
        await Timer(self.clk.period * self.clk.input_driving_ratio * 0.5, units=self.clk.units)
        self.dut.d_bus_hready.value = 0

    async def reset_start_transaction(self):
        await RisingEdge(self.clk.clk_vif.getClockSignal())
        await Timer(self.clk.period * self.clk.input_driving_ratio * 0.5, units=self.clk.units)
        self.dut.start_transaction.value = 0
        self.dut.d_bus_hready.value = 0

    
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
                # self.dut.d_bus_hready.value = 0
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
        if self.trans_in_progress >= 2:
            return
        command :SeqItem = await self.seq_item_port.get_next_item()
        self.logger.debug(f"Sent command: {command}")
        self.trans_in_progress += 1
        self.set_hready(True)
        self.dut.address.value = command.tb_addr
        self.dut.bytes_copied.value = command.bytes
        self.dut.write_op.value = command.write_op
        self.dut.sign_extension.value = command.sign_extension
        self.dut.write_data.value = command.tb_data if command.write_op else random.getrandbits(32)
        self.dut.start_transaction.value = 1
        self.seq_item_port.item_done()
        transaction_started = False
        while not transaction_started:
            await self.clk.WaitOutputSamplingTime()
            # transaction_started = self.trans_in_progress == 1 or int(self.dut.load_store_done.value) == 1
            transaction_started = int(self.dut.d_bus_hready.value) == 1
        # await RisingEdge(self.clk.clk_vif.getClockSignal())
        cocotb.start_soon(self.reset_start_transaction())
        await self.drive_bus_signal(command)
        self.trans_in_progress -= 1
        await self.reset_hready()



    async def run_phase(self):
        await FallingEdge(self.dut.rst)
        while True:  
            await self.clk.WaitDrivingTime()
            cocotb.start_soon(self.drive_lsu_seq())