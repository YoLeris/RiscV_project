from pyuvm import *
import pyuvm
from env.env import Env
from cocotb.triggers import ClockCycles

from val.tb_templates.sequence.seq import AluSeqAllOp


@pyuvm.test()
class BaseTest(uvm_test):
    def build_phase(self):
        self.env = Env.create("env", self)

    async def run_phase(self):
        self.logger.debug("Start run_phase")
        self.raise_objection()
        seqr = ConfigDB().get(self, "", "SEQR")
        seq = AluSeqAllOp.create("seq")
        await seq.start(seqr)
        await ClockCycles(cocotb.top.clk, 3)  # to do last transaction
        self.drop_objection()

    # def end_of_elaboration_phase(self):
    #     self.set_logging_level_hier(INFO)
