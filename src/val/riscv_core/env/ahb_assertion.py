from pyuvm import *
from cocotb.triggers import RisingEdge, FallingEdge
from common.enum.ahb_enum import HTRANS_TYPE


class AhbAssertion(uvm_component):
    def __init__(self, name, parent, ahb_if):
        super().__init__(name, parent)
        self.ahb = ahb_if
        self.clk = cocotb.top.clk
        self.transferNb = 0

    # def build_phase(self):
    #     self.ap = uvm_analysis_port("ap", self)

    # def connect_phase(self):
    #     return super().connect_phase()

    async def transfer_assertion(self):
        if self.transferNb == 1:
            if self.ahb.hready.value == 0:
                return
        self.transferNb += 1
        self.logger.debug(f"Start assertion of a transfer.")
        writeTransfer = self.ahb.hwrite.value
        address = self.ahb.haddr.value

        await RisingEdge(self.clk)
        while self.ahb.hready.value == 0:
            await RisingEdge(self.clk)
        # assert (address != self.ahb.haddr.value) and (self.ahb.htrans.value == HTRANS_TYPE.NONSEQUENTIAL), f"AHB {'Write' if writeTransfer else 'Read'} transfer kept the same address while requesting a new transfer (previous address {address} current address {self.ahb.haddr.value})"
        await FallingEdge(self.clk)
        self.transferNb -= 1

    
    async def run_phase(self):
        while True:
            await RisingEdge(self.clk)
            if self.ahb.htrans.value == HTRANS_TYPE.NONSEQUENTIAL:
                cocotb.start_soon(self.transfer_assertion())