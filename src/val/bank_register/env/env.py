from pyuvm import *

from .Monitor import Monitor
from .driver import Driver
from .scoreboard import AluScoreboard
from sequence.seq_item import SeqItem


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
        self.tr_mon = Monitor("tr_mon", self)
        self.scoreboard = AluScoreboard("scoreboard", self)
        self.coverage = Coverage("coverage", self)
        self.driver = Driver("driver", self)
        self.seqr = uvm_sequencer("seqr", self)
        ConfigDB().set(None, "*", "SEQR", self.seqr)

    def connect_phase(self):
        self.tr_mon.ap.connect(self.scoreboard.tr_export)
        self.tr_mon.ap.connect(self.coverage.analysis_export)
        self.driver.seq_item_port.connect(self.seqr.seq_item_export)