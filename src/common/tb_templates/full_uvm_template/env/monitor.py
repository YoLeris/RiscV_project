from pyuvm import *
from .clk_agent import ClockAgent
from cocotb.triggers import RisingEdge, FallingEdge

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

    async def run_phase(self):
        while True:
            await self.clk.WaitInputSamplingTime()
            #TODO Change sampling method
            data = self.dut.i_bus_hready.value
            self.ap.write(data)
            
        