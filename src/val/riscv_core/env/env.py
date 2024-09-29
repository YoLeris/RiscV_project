from pyuvm import *
from env.scoreboard import Scoreboard
from env.clk_agent import ClockAgent
from env.reg_backdoor_agent import RegisterBackdoorAgent
from sequence.riscv_instruction_seq_item import RiscVInstructionSeqItem
from env.monitor import Monitor
from env.driver import Driver
from env.ahb_assertion import AhbAssertion
from env.assertion import Assertion
from env.mem_agent import SimpleMemAgent
from env.ahb_agent import AHBAgent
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
    def __init__(self, name, parent, nb_instruction_expected=0):
        super().__init__(name, parent)
        self.nb_instruction_expected = nb_instruction_expected

    def build_phase(self):
        self.mon = Monitor("mon", self)
        self.scoreboard = Scoreboard("scoreboard", self, nb_instruction_expected=self.nb_instruction_expected)
        self.coverage = Coverage("coverage", self)
        self.driver = Driver("driver", self)
        self.seqr = uvm_sequencer("seqr", self)
        ConfigDB().set(None, "*", "SEQR", self.seqr)
        self.clk_agent = ClockAgent("clk_agent", self, 10)
        self.reg_agent = RegisterBackdoorAgent("reg_agent", self, cocotb.top.rv_core.bank_register)
        self.simple_mem = SimpleMemAgent("simple_memory", self)
        self.data_bus_agent = AHBAgent("data_bus_agent", self, "d_bus_")
        self.reg_agent.clk_agent = self.clk_agent
        self.driver.clk = self.clk_agent
        self.driver.reg = self.reg_agent
        self.driver.mem = self.simple_mem
        self.mon.clk = self.clk_agent
        self.mon.reg = self.reg_agent
        self.mon.mem = self.simple_mem
        self.data_bus_agent.mem = self.simple_mem
        self.data_bus_agent.clk = self.clk_agent
        self.ibus_assertion = AhbAssertion("i_bus_assertion", self, cocotb.top.i_bus)
        self.assertion = Assertion("assertion", self)


    def connect_phase(self):
        self.mon.ap.connect(self.scoreboard.tr_export)
        self.driver.seq_item_port.connect(self.seqr.seq_item_export)
        