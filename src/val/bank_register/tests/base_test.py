from pyuvm import *
import pyuvm
from env.env import Env
from cocotb.triggers import ClockCycles

from sequence.seq import Seq


@pyuvm.test()
class BaseTest(uvm_test):
    def build_phase(self):
        self.logger.info("Start build_phase")
        self.env = Env.create("env", self)

    async def run_phase(self):
        self.logger.info("Start run_phase")
        self.raise_objection()
        seqr = ConfigDB().get(self, "", "SEQR")
        seq = Seq.create("seq")
        await seq.start(seqr)
        await ClockCycles(cocotb.top.clk, 3)  # to do last transaction
        self.drop_objection()

    def end_of_elaboration_phase(self):
        self.set_logging_level_hier(DEBUG)
