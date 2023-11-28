from pyuvm import *
from .alu_bfm import AluOps, AluBfm
from .alu_scoreboard import AluScoreboard
from sequence.alu_seq_item import AluSeqItem


class Coverage(uvm_subscriber):

    def end_of_elaboration_phase(self):
        self.cvg = set()

    def write(self, cmd):
        tr :AluSeqItem = cmd
        self.cvg.add(tr.operation)

    def check_phase(self):
        if len(set(AluOps) - self.cvg) > 0:
            self.logger.error(f"Functional coverage error. "
                              f"Missed: {set(AluOps)-self.cvg}")

class Monitor(uvm_component):
    def __init__(self, name, parent, method_name):
        super().__init__(name, parent)
        self.method_name = method_name
        self.bfm :AluBfm = None

    def build_phase(self):
        self.ap = uvm_analysis_port("ap", self)
        self.bfm = AluBfm()
        self.get_method = getattr(self.bfm, self.method_name)
    
    # def end_of_elaboration_phase(self):
    #     self.get_method = getattr(self.bfm, self.method_name)

    async def run_phase(self):
        self.logger.debug("Start run_phase")
        while True:
            datum = await self.get_method()
            self.ap.write(datum)
            self.logger.debug(f"Transaction sampled : {datum}")
        
class Driver(uvm_driver):
    def start_of_simulation_phase(self):
        self.bfm = AluBfm()

    async def run_phase(self):
        self.logger.debug("Start run_phase")
        await self.bfm.startup_bfms()
        self.logger.debug("Begin infinite loop")
        while True:
            command = await self.seq_item_port.get_next_item()
            self.logger.debug(f"Command retrieved : {command}")
            await self.bfm.send_op(command)
            self.logger.debug(f"Sent command: {command}")
            self.seq_item_port.item_done()    

class AluEnv(uvm_env):

    def build_phase(self):
        self.cmd_mon = Monitor("cmd_mon", self, "get_cmd")
        self.result_mon = Monitor("result_mon", self, "get_result")
        self.scoreboard = AluScoreboard("scoreboard", self)
        self.coverage = Coverage("coverage", self)
        self.driver = Driver("driver", self)
        self.seqr = uvm_sequencer("seqr", self)
        # self.bfm = AluBfm()
        # self.logger.info(f"BFM created : {self.bfm}")
        ConfigDB().set(None, "*", "ALU_SEQR", self.seqr)

    def connect_phase(self):
        self.cmd_mon.ap.connect(self.scoreboard.cmd_export)
        self.cmd_mon.ap.connect(self.coverage.analysis_export)
        self.result_mon.ap.connect(self.scoreboard.result_export)
        self.driver.seq_item_port.connect(self.seqr.seq_item_export)
        # self.driver.bfm = self.bfm
        # self.cmd_mon.bfm = self.bfm
        # self.result_mon.bfm = self.bfm