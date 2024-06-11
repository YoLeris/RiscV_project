from pyuvm import *
from .clk_agent import ClockAgent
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

    def connect_phase(self):
        if self.clk is None:
            raise TypeError(f"Clock agent not send to {self.get_name()}")
        return super().connect_phase()
    
    async def sample_transaction(self):
        tr = SeqItem("sampled_tr")

        # Sample input and output just before rising clock at the end of the decode phase
        tr.tb_addr = int(self.dut.address.value)
        tr.bus_addr = int(self.dut.d_bus_haddr.value)
        tr.bytes = int(self.dut.bytes_copied.value)
        tr.write_op = int(self.dut.write_op.value)
        tr.sign_extension = int(self.dut.sign_extension.value)
        tr.calculate_operation()
        if tr.write_op == 1:
            tr.tb_data = int(self.dut.write_data.value)
            tr.bus_data = int(self.dut.d_bus_hwdata.value)
            tr.bus_strb = int(self.dut.d_bus_hwstrb.value)
        
        # Assert AHB protocol
        hsize = self.dut.d_bus_hsize.value
        htrans = self.dut.d_bus_htrans.value
        assert hsize == 2
        assert htrans == HTRANS_TYPE.NONSEQUENTIAL

        done = False
        hready = 0
        hresp = 0
        hrdata = 0
        self.logger.debug(f"First part of the sampled transaction : {tr}")
        first_loop = True
        while not done:
            await self.clk.WaitOutputSamplingTime()

            # Sample input and output just before rising clock at the end of the data phase of AHB
            hready = int(self.dut.d_bus_hready.value)
            hresp = int(self.dut.d_bus_hresp.value)
            hrdata = int(self.dut.d_bus_hrdata.value)
            done = hready

            # Assertion of load_store_started signal
            if first_loop:
                load_store_started = int(self.dut.load_store_started.value)
                assert load_store_started == 1
                first_loop = False
            # assert int(self.dut.load_store_done.value) == 0

        # Assertion of load_store_done signal
        await self.clk.WaitOutputSamplingTime()
        assert self.dut.load_store_done.value == 1
        
        tr.bus_hresp = hresp
        if tr.write_op == 0:
            tr.bus_data = hrdata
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
            #TODO Change sampling method
            # data = self.dut.d_bus_hready.value
            # self.ap.write(data)
            
        