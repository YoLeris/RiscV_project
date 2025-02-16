from pyuvm import *
from cocotb.triggers import RisingEdge, FallingEdge
from common.enum.ahb_enum import HTRANS_TYPE
from env.mem_agent import SimpleMemAgent
from common.agents.clk_agent import ClockAgent


class AHBAgent(uvm_component):
    def __init__(self, name, parent, busName):
        super().__init__(name, parent)
        self.dut = cocotb.top
        self.__unhandleAHBTrans = 0
        self.mem :SimpleMemAgent = None
        self.clk :ClockAgent = None
        self.__busName = busName

    def connect_phase(self):
        if self.mem is None:
            raise TypeError(f"Memory agent was not sent to {self.get_name()}")
        if self.clk is None:
            raise TypeError(f"Clock agent not send to {self.get_name()}")
        return super().connect_phase()
    
    @property
    def haddr(self):
        return int(self.dut.__getattr__(self.__busName + "haddr").value)
    @property
    def hsize(self):
        return int(self.dut.__getattr__(self.__busName + "hsize").value)
    @property
    def hwdata(self):
        return int(self.dut.__getattr__(self.__busName + "hwdata").value)
    @property
    def hwstrb(self):
        return int(self.dut.__getattr__(self.__busName + "hwstrb").value)
    @property
    def htrans(self):
        return int(self.dut.__getattr__(self.__busName + "htrans").value)
    @property
    def hwrite(self):
        return int(self.dut.__getattr__(self.__busName + "hwrite").value)
    @property
    def hready(self):
        return int(self.dut.__getattr__(self.__busName + "hready").value)
    @property
    def hrdata(self):
        return int(self.dut.__getattr__(self.__busName + "hrdata").value)
    @hrdata.setter
    def hrdata(self, val):
        self.dut.__getattr__(self.__busName + "hrdata").value = val
    @property
    def hresp(self):
        return int(self.dut.__getattr__(self.__busName + "hresp").value)
    @hresp.setter
    def hresp(self, val):
        self.dut.__getattr__(self.__busName + "hresp").value = val
    @property
    def hreadyout(self):
        return int(self.dut.__getattr__(self.__busName + "hreadyout").value)
    @hreadyout.setter
    def hreadyout(self, val):
        self.dut.__getattr__(self.__busName + "hreadyout").value = val
    

    async def handleWriteAccess(self):
        hresp = 0
        
        try:
            self.mem.WriteMemWord(self.haddr, self.hwdata, self.hwstrb)
        except ValueError:
            hresp = 1
        await self.clk.WaitDrivingTime()
        self.hreadyout = 1
        self.hresp = hresp

    async def handleReadAccess(self):
        hresp = 0
        try:
            val = self.mem.ReadMemWord(self.haddr)
        except ValueError:
            val = 0
            hresp = 1
        await self.clk.WaitDrivingTime()
        self.hreadyout = 1
        self.hrdata = val
        self.hresp = hresp

    async def run_phase(self):
        while True:
            await self.clk.WaitOutputSamplingTime()
            if self.htrans == HTRANS_TYPE.NONSEQUENTIAL:
                if self.hwrite:
                    cocotb.start_soon(self.handleWriteAccess())
                else:
                    cocotb.start_soon(self.handleReadAccess())
            elif self.htrans != HTRANS_TYPE.IDLE:
                self.logger.error(f"AHB Transaction {self.htrans} not handle")
                self.__unhandleAHBTrans += 1


    def report_phase(self):
        super().report_phase()
        error = 0
        if self.__unhandleAHBTrans != 0:
            self.logger.error(f"Number of Errors"
                              f"\n\tUnhandled AHB Transaction : {self.__unalignedAdr}")
            error = 1
        # self.logger.warning(f"Number of Warnings"
        #                     f"\n\tUninitialised address : {self.__uninitialiseAdr}"
        #                     f"\n\tValue above maximum word value : {self.__valueAboveMax}")
        assert error == 0