import cocotb
from cocotb.triggers import FallingEdge

from pyuvm import uvm_driver

from sequence.seq_item import SeqItem


class Driver(uvm_driver):
    def start_of_simulation_phase(self):
        self.dut = cocotb.top

    async def run_phase(self):
        self.logger.debug("Start run_phase")
        await self.drive_initial_signals()
        while True:
            tr :SeqItem = await self.seq_item_port.get_next_item()
            await FallingEdge(self.dut.clk)
            self.logger.debug(f"Sent command: {tr}")
            self.dut.rd_reg1_index.value = tr.i_rd_a
            self.dut.rd_reg2_index.value = tr.i_rd_b
            self.dut.wr_reg_index.value  = tr.i_wr
            self.dut.wr_reg_word.value   = tr.w_wr
            self.dut.wr_en.value         = tr.wr_en
            self.seq_item_port.item_done()
    
    async def drive_initial_signals(self):
        self.dut.rd_reg1_index.value = 0
        self.dut.rd_reg2_index.value = 0
        self.dut.wr_reg_index.value  = 0
        self.dut.wr_reg_word.value   = 0
        self.dut.wr_en.value         = 0
        await FallingEdge(self.dut.rst)