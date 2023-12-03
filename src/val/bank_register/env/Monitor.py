import cocotb


from pyuvm import uvm_analysis_port, uvm_component
from cocotb.triggers import FallingEdge, RisingEdge

from sequence.seq_item import SeqItem


class Monitor(uvm_component):
    def __init__(self, name, parent):
        super().__init__(name, parent)
        self.dut = cocotb.top

    def build_phase(self):
        self.ap = uvm_analysis_port("ap", self)

    async def run_phase(self):
        await FallingEdge(self.dut.clk)
        while True:
            await RisingEdge(self.dut.clk)  
            tr :SeqItem = SeqItem("tr_sampled")
            tr.i_rd_a = int(self.dut.rd_reg1_index)
            tr.i_rd_b = int(self.dut.rd_reg2_index)
            tr.i_wr = int(self.dut.wr_reg_index)
            tr.w_wr = int(self.dut.wr_reg_word)
            tr.wr_en = bool(self.dut.wr_en)
            await FallingEdge(self.dut.clk) # TODO Sample Output just before the rising edge
            tr.w_rd_a = int(self.dut.rd_reg1_word)
            tr.w_rd_b = int(self.dut.rd_reg2_word)
            self.ap.write(tr)
            self.logger.debug(f"Transaction sampled : {tr}")