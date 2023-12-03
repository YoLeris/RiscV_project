from pyuvm import *
from .bfm import AluOps, Bfm
from .scoreboard import AluScoreboard
from val.tb_templates.sequence.seq_item import SeqItem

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

class Monitor(uvm_component):
    def __init__(self, name, parent, method_name):
        super().__init__(name, parent)
        self.method_name = method_name
        self.bfm :Bfm = None

    def build_phase(self):
        self.ap = uvm_analysis_port("ap", self)
        self.bfm = Bfm()
        self.get_method = getattr(self.bfm, self.method_name)

    async def run_phase(self):
        while True:
            datum = await self.get_method()
            self.ap.write(datum)
            self.logger.debug(f"Transaction sampled : {datum}")
        
class Driver(uvm_driver):
    def start_of_simulation_phase(self):
        self.bfm = Bfm()

    async def run_phase(self):
        await self.bfm.startup_bfms()
        while True:
            command = await self.seq_item_port.get_next_item()
            self.logger.debug(f"Sent command: {command}")
            await self.bfm.send_op(command)
            self.seq_item_port.item_done()    

class AluEnv(uvm_env):

    def build_phase(self):
        self.cmd_mon = Monitor("cmd_mon", self, "get_cmd")
        self.result_mon = Monitor("result_mon", self, "get_result")
        self.scoreboard = AluScoreboard("scoreboard", self)
        self.coverage = Coverage("coverage", self)
        self.driver = Driver("driver", self)
        self.seqr = uvm_sequencer("seqr", self)
        ConfigDB().set(None, "*", "SEQR", self.seqr)

    def connect_phase(self):
        self.cmd_mon.ap.connect(self.scoreboard.cmd_export)
        self.cmd_mon.ap.connect(self.coverage.analysis_export)
        self.result_mon.ap.connect(self.scoreboard.result_export)
        self.driver.seq_item_port.connect(self.seqr.seq_item_export)