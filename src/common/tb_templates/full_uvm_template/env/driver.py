from pyuvm import *
from env.clk_agent import ClockAgent
from cocotb.triggers import RisingEdge, FallingEdge


        
class Driver(uvm_driver):
    def __init__(self, name, parent):
        super().__init__(name, parent)
        self.dut = cocotb.top
        self.clk :ClockAgent = None

    def connect_phase(self):
        if self.clk is None:
            raise TypeError(f"Clock agent not send to {self.get_name()}")
        return super().connect_phase()

    async def run_phase(self):
        await FallingEdge(self.dut.rst)
        while True:
            command = await self.seq_item_port.get_next_item()
            self.logger.debug(f"Sent command: {command}")
            #TODO Drive input signal
            self.seq_item_port.item_done()    
