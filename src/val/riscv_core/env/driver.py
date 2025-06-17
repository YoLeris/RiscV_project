from pyuvm import *
from common.enum.ahb_enum import HTRANS_TYPE
from env.reg_backdoor_agent import RegisterBackdoorAgent
from common.agents.clk_agent import ClockAgent
from env.mem_agent import SimpleMemAgent
from cocotb.triggers import RisingEdge, FallingEdge
from sequence.riscv_instruction_seq_item import RiscVInstructionSeqItem
from common.agents.ahb_manager_agent import AHBTransfer
from common.agents.master_slave_bus import SlaveInterface
import random
import math

        
class Driver(uvm_driver):
    def __init__(self, name, parent):
        super().__init__(name, parent)
        self.dut = cocotb.top
        self.reg :RegisterBackdoorAgent = None 
        self.mem :SimpleMemAgent = None
        self.clk :ClockAgent = None
        self.d_bus_slave_port :SlaveInterface = None
        self.i_bus_slave_port :SlaveInterface = None
        self.passif: bool = False

    def connect_phase(self):
        if self.reg is None:
            raise TypeError(f"Register agent not send to {self.get_name()}")
        if self.mem is None:
            raise TypeError(f"Memory agent not send to {self.get_name()}")
        if self.clk is None:
            raise TypeError(f"Clock agent not send to {self.get_name()}")
        if self.d_bus_slave_port is None:
            raise TypeError(f"Slave Interface not send to {self.get_name()}")
        if self.i_bus_slave_port is None:
            raise TypeError(f"Slave Interface not send to {self.get_name()}")
        return super().connect_phase()
    
    async def WaitInstrReadReq(self):
        htrans = self.dut.i_bus_htrans.value
        hwrite = self.dut.i_bus_hwrite.value
        hready = self.dut.i_bus_hready.value
        self.logger.debug(f"Entering WaitInstrReadReq")
        # Does not take care of hready signal as ahb protocol is not clear how this signal should be driven at the start
        # Find a better way for this
        while (HTRANS_TYPE.NONSEQUENTIAL != htrans) or (hwrite != 0):# or (hready == 0):
            await self.clk.WaitOutputSamplingTime()
            htrans = self.dut.i_bus_htrans.value
            hwrite = self.dut.i_bus_hwrite.value
            hready = self.dut.i_bus_hready.value
            if htrans == HTRANS_TYPE.IDLE:
                self.dut.i_bus_hreadyout.value = 1
        self.logger.debug(f"Exiting WaitInstrReadReq")


    async def run_phase(self):
        # self.set_logging_level_hier(DEBUG)
        self.dut.new_pc_addr.value = 0
        self.dut.load_pc.value = 0
        await FallingEdge(self.dut.rst)
        cocotb.start_soon(self.handle_dbus())
        cocotb.start_soon(self.handle_ibus())

    async def handle_dbus(self):
        while True:
            tr :AHBTransfer = None
            tr = await self.d_bus_slave_port.get()
            try:
                if tr.hwrite:
                    self.mem.WriteMemWord(tr.haddr, tr.hwdata, tr.hwstrb)
                else:
                    tr.hrdata = self.mem.ReadMemWord(tr.haddr)
            except:
                tr.hresp = 1
                tr.hrdata = random.getrandbits(32)
            else:
                tr.hresp = 0
            await self.d_bus_slave_port.put(tr)

    async def handle_ibus(self):
        if self.passif:
            while True:
                tr :AHBTransfer = None
                # self.logger.info("Entering while loop")
                tr = await self.i_bus_slave_port.get()
                # self.logger.info(f"Transfer received : {tr}")
                assert tr.hwrite == 0
                if tr.htrans == HTRANS_TYPE.IDLE:
                    tr.hrdata = 0
                    tr.hresp = 0
                else:
                    try:
                        tr.hrdata = self.mem.ReadMemWord(tr.haddr)
                    except:
                        tr.hresp = 1
                        tr.hrdata = random.getrandbits(32)
                    else:
                        tr.hresp = 0
                    self.logger.debug(f"Transfer received on ibus : {tr}")
                await self.i_bus_slave_port.put(tr)
        else:
            while True:
                tr :AHBTransfer = None
                tr = await self.i_bus_slave_port.get()
                self.logger.debug(f"Read request received from the Slave manager {tr}")
                assert tr.hwrite == False
                tr.hresp = 0    #TODO Handle error scenario here
                if tr.htrans == HTRANS_TYPE.NONSEQUENTIAL:
                    instr :RiscVInstructionSeqItem = await self.seq_item_port.get_next_item()
                    instr.instrTesting.setupSystemForInstruction(self.reg, self.mem)
                    # TODO handle delay
                    self.logger.info(f"Transaction received : {instr}")
                    tr.hrdata = instr.rv_instr.instruction_value
                    await self.i_bus_slave_port.put(tr)
                    self.seq_item_port.item_done()
                else:
                    tr.hrdata = 0   # TODO Randomize value
                    await self.i_bus_slave_port.put(tr)
                
            
            
            

