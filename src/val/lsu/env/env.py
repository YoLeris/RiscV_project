from pyuvm import *
from .scoreboard import Scoreboard
from sequence.seq_item import SeqItem
from common.agents.clk_agent import ClockAgent
from common.agents.ahb_manager_agent import AHBManagerAgent
from common.agents.master_slave_bus import MasterSlaveBus
from .monitor import Monitor
from .driver import Driver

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

    def build_phase(self):
        self.clk_agent = ClockAgent("clock_agent", self, 11)
        self.scoreboard :Scoreboard = Scoreboard("scoreboard", self)
        self.monitor = Monitor("monitor", self)
        self.coverage = Coverage("coverage", self)
        self.driver = Driver("driver", self)
        self.seqr = uvm_sequencer("seqr", self)
        self.ahb_agent = AHBManagerAgent('ahb_agent', self, 'd_bus_')
        self.ahb2driver_bus = MasterSlaveBus()
        self.driver.clk = self.clk_agent
        self.driver.slave_port = self.ahb2driver_bus.slave
        self.monitor.clk = self.clk_agent
        self.ahb_agent.clk = self.clk_agent
        self.ahb_agent.master_port = self.ahb2driver_bus.master
        ConfigDB().set(None, "*", "SEQR", self.seqr)

    def connect_phase(self):
        self.monitor.ap.connect(self.scoreboard.tr_export)
        self.monitor.ap.connect(self.coverage.analysis_export)
        self.ahb_agent.ap.connect(self.monitor.tr_export)
        self.driver.seq_item_port.connect(self.seqr.seq_item_export)