from pyuvm import *
from env.scoreboard import Scoreboard
from common.agents.clk_agent import ClockAgent
from env.reg_backdoor_agent import RegisterBackdoorAgent
from env.monitor import Monitor
from env.driver import Driver
from env.ahb_assertion import AhbAssertion
from env.assertion import Assertion
from env.mem_agent import SimpleMemAgent
from env.EndSimulationMonitor import EndSimulationMonitor
from common.agents.ahb_manager_agent import AHBManagerAgent
from common.agents.ahb_slave_agent import AHBSlaveAgent
from common.agents.master_slave_bus import MasterSlaveBus
import enum


#TODO Add a class working as an interface to make writing to signal more easy/portable
#TODO Add the top level file and set it up automatically
class Coverage(uvm_subscriber):

    def end_of_elaboration_phase(self):
        self.cvg = set()

    def write(self, cmd):
        tr :SeqItem = cmd
        # self.cvg.add(tr.operation)    #TODO Change the coverage method

    def check_phase(self):
        pass        #TODO Change the checking method
        # if len(set(AluOps) - self.cvg) > 0:
        #     self.logger.error(f"Functional coverage error. "
        #                       f"Missed: {set(AluOps)-self.cvg}")

class Env(uvm_env):
    def __init__(self, name, parent, nb_instruction_expected=0, load_program=False):
        super().__init__(name, parent)
        self.nb_instruction_expected = nb_instruction_expected
        self.load_program = load_program
        self.binfile = None

    def build_phase(self):
        if not self.load_program:
            self.mon = Monitor("mon", self)
            self.scoreboard = Scoreboard("scoreboard", self, nb_instruction_expected=self.nb_instruction_expected)
        self.coverage = Coverage("coverage", self)
        self.driver = Driver("driver", self)
        self.seqr = uvm_sequencer("seqr", self)
        ConfigDB().set(None, "*", "SEQR", self.seqr)
        self.clk_agent = ClockAgent("clk_agent", self, 10)
        self.reg_agent = RegisterBackdoorAgent("reg_agent", self, cocotb.top.rv_core.bank_register)
        self.simple_mem = SimpleMemAgent("simple_memory", self)
        self.d_bus_ahb_agent = AHBManagerAgent('d_bus_ahb_agent', self, 'd_bus_')
        self.i_bus_ahb_agent = AHBSlaveAgent('i_bus_ahb_agent', self, 'i_bus_')
        self.ahb2driver_d_bus = MasterSlaveBus()
        self.ahb2driver_i_bus = MasterSlaveBus()
        self.reg_agent.clk_agent = self.clk_agent
        self.driver.clk = self.clk_agent
        self.driver.reg = self.reg_agent
        self.driver.mem = self.simple_mem
        self.driver.d_bus_slave_port = self.ahb2driver_d_bus.slave
        self.driver.i_bus_slave_port = self.ahb2driver_i_bus.slave
        if self.load_program:
            self.driver.passif = True
            self.end_mon = EndSimulationMonitor("end_mon", self)
        else:
            self.mon.clk = self.clk_agent
            self.mon.reg = self.reg_agent
            self.mon.mem = self.simple_mem
        self.d_bus_ahb_agent.clk = self.clk_agent
        self.d_bus_ahb_agent.master_port = self.ahb2driver_d_bus.master
        self.i_bus_ahb_agent.clk = self.clk_agent
        self.i_bus_ahb_agent.master_port = self.ahb2driver_i_bus.master
        self.ibus_assertion = AhbAssertion("i_bus_assertion", self, cocotb.top.i_bus)
        self.assertion = Assertion("assertion", self)


    def connect_phase(self):
        if self.load_program:
            self.simple_mem.LoadBinary(self.binfile)
            self.d_bus_ahb_agent.ap.connect(self.end_mon.tr_export)
        else:
            self.mon.ap.connect(self.scoreboard.tr_export)
        self.driver.seq_item_port.connect(self.seqr.seq_item_export)
        