from pyuvm import *
from common.agents.clk_agent import ClockAgent
from cocotb.triggers import RisingEdge, FallingEdge
from sequence.seq_item import SeqItem
from env.ops import HTRANS_TYPE

class Monitor(uvm_component):
    def __init__(self, name, parent):
        super().__init__(name, parent)
        self.dut = cocotb.top
        self.clk :ClockAgent = None

    def build_phase(self):
        self.ap = uvm_analysis_port("ap", self)
        self.tr_fifo = uvm_tlm_analysis_fifo("tr_fifo", self)
        self.tr_get_port = uvm_get_port("tr_get_port", self)
        self.tr_export = self.tr_fifo.analysis_export

    def connect_phase(self):
        self.tr_get_port.connect(self.tr_fifo.get_export)
        if self.clk is None:
            raise TypeError(f"Clock agent not send to {self.get_name()}")
        return super().connect_phase()
    
    async def sample_transaction(self):
        tr = SeqItem("sampled_tr")

        # Sample input and output just before rising clock at the end of the decode phase
        tr.tb_addr = int(self.dut.address.value)
        tr.bytes = int(self.dut.bytes_copied.value)
        tr.write_op = int(self.dut.write_op.value)
        tr.sign_extension = int(self.dut.sign_extension.value)
        tr.calculate_operation()
        if tr.write_op == 1:
            tr.tb_data = int(self.dut.write_data.value)
        
        # Assert AHB protocol
        hsize = self.dut.d_bus_hsize.value
        htrans = self.dut.d_bus_htrans.value
        assert hsize == 2
        assert htrans == HTRANS_TYPE.NONSEQUENTIAL
        tr.bus = await self.tr_get_port.get()
        
        if tr.write_op == 0:
            tr.tb_data = int(self.dut.read_data.value)
        
        self.ap.write(tr)
        self.logger.info(f"Transaction sampled : {tr}")


    async def run_phase(self):
        self.set_logging_level_hier(DEBUG)
        while True:
            await self.clk.WaitOutputSamplingTime()
            start_transaction = int(self.dut.start_transaction.value)
            hready = int(self.dut.d_bus_hready.value)
            self.logger.debug(f"start_transaction : {start_transaction}\thready : {hready}")
            if start_transaction and hready:
                self.logger.info("Start transaction sampling")
                cocotb.start_soon(self.sample_transaction())
            
        