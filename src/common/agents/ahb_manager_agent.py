import cocotb
from pyuvm import *
from cocotb.triggers import Timer, RisingEdge, FallingEdge
from common.agents.clk_agent import ClockAgent
from common.agents.master_slave_bus import MasterInterface
from common.enum.ahb_enum import HTRANS_TYPE
from dataclasses import dataclass


@dataclass
class AHBTransfer:
    haddr: int
    hsize: int
    hwdata: int
    hwstrb: int
    htrans: HTRANS_TYPE
    hwrite: bool
    hrdata: int = None
    hresp: bool = None

    def __str__(self) -> str:
        s = f"{'Write' if self.hwrite else 'Read'} of {2**self.hsize}B @ 0x{self.haddr:08X}. Type : {self.htrans} " 
        if self.hwrite:
            s += f"Value : 0x{self.hwdata:08X} hrstrb : {self.hwstrb:02X}."
        else:
            s += f"Value : 0x{self.hrdata:08X}'" if not self.hrdata is None else ""
        return s
    

class AHBManagerAgent(uvm_component):

    def __init__(self, name, parent, busName):
        super().__init__(name, parent)
        self.dut = cocotb.top
        self.__busName = busName
        self.clk :ClockAgent = None
        self.__unhandleAHBTrans = 0
        self.master_port :MasterInterface = None

    def build_phase(self):
        self.ap = uvm_analysis_port("ap", self)

    def connect_phase(self):
        if self.clk is None:
            raise TypeError(f"Clock agent not send to {self.get_name()}")
        if self.master_port is None:
            raise TypeError(f"Master port not send to {self.get_name()}")
        return super().connect_phase()
    
    def end_of_elaboration_phase(self):
        self.set_logging_level_hier(INFO)

    async def run_phase(self):
        self.logger.debug(f"Start run_phase")
        self.logger.debug(f"bus name : {self.__busName}")
        cocotb.start_soon(self.monitor_bus())
        await FallingEdge(self.dut.rst)
        await self.clk.WaitDrivingTime()
        self.hready = 1
        self.logger.debug(f"HREADY signal after initial setup : {self.hready}")
        while True:
            await self.clk.WaitOutputSamplingTime()
            # New transaction send by the manager and previous transaction is done
            if self.hready:
                if self.htrans == HTRANS_TYPE.NONSEQUENTIAL:   
                    cocotb.start_soon(self.handleAHBTransfer())
                elif self.htrans != HTRANS_TYPE.IDLE:
                    self.logger.error(f"AHB Transaction {self.htrans} not handle")
                    self.__unhandleAHBTrans += 1
            await Timer(10, units='ps')
    
        
    async def handleAHBTransfer(self):
        self.logger.debug(f"Start handling a new AHB transaction")
        tr = AHBTransfer(self.haddr, self.hsize, self.hwdata, self.hwstrb, self.htrans, self.hwrite)
        await self.clk.RisingEdge()
        self.logger.debug("Drive hready to 0 after rising edge of the clock to make sure the next transaction is not started")
        self.hready = 0
        self.logger.debug(f"Send transaction to the slave model : {tr}")
        await self.master_port.put(tr)
        tr :AHBTransfer = await self.master_port.get()
        self.logger.debug(f"Receive response transaction from the slave model : {tr}")
        #TODO handle delay
        await self.clk.WaitDrivingTime()
        self.logger.debug("Drive ahb response for the data phase")
        self.hready = 1
        self.hrdata = tr.hrdata if tr.hrdata is not None else 0
        self.hresp = tr.hresp

    async def monitor_bus(self):
        while True:
            await self.clk.WaitOutputSamplingTime()
            # New transaction send by the manager and previous transaction is done
            if self.htrans == HTRANS_TYPE.NONSEQUENTIAL and self.hready:
                cocotb.start_soon(self.monitorDataPhase())
    
    async def monitorDataPhase(self):
        tr = AHBTransfer(self.haddr, self.hsize, self.hwdata, self.hwstrb, self.htrans, self.hwrite)
        while True:
            await self.clk.WaitOutputSamplingTime()
            if self.hready:
                tr.hrdata = self.hrdata
                tr.hresp = self.hresp
                self.ap.write(tr)
                self.logger.debug(f"Transaction send : {tr}")
                return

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
    def hready(self):
        return int(self.dut.__getattr__(self.__busName + "hready").value)
    @hready.setter
    def hready(self, val):
        self.dut.__getattr__(self.__busName + "hready").value = val