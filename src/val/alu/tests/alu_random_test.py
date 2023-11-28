from pyuvm import *
import pyuvm
from env.alu_env import AluEnv
from env.alu_ops import AluOps
from cocotb.triggers import ClockCycles
import random

from sequence.alu_seq import AluSeqAllOp


@pyuvm.test()
class AluRandomTest(uvm_test):
    def build_phase(self):
        self.env = AluEnv.create("env", self)

    async def run_phase(self):
        self.logger.debug("Start run_phase")
        self.raise_objection()
        seqr = ConfigDB().get(self, "", "ALU_SEQR")
        seq = AluSeqAllOp.create("seq")
        await seq.start(seqr)
        # await seq.start()
        await ClockCycles(cocotb.top.clk, 3)  # to do last transaction
        self.drop_objection()

    def end_of_elaboration_phase(self):
        self.set_logging_level_hier(INFO)
    
    def report_phase(self):
        super().report_phase()
        self.logger.info("Test just has ended. Exiting simulation.")
