from pyuvm import *
from cocotb.triggers import RisingEdge



class Assertion(uvm_component):
    def __init__(self, name, parent):
        super().__init__(name, parent)
        self.dut = cocotb.top

    async def run_phase(self):
        while True:
            await RisingEdge(self.dut.clk)
            assert self.dut.rv_core.instr_multiplexor.multiple_subordinate_selected.value == 0, "ERROR : multiple subordinate selected"