from pyuvm import *
import pyuvm
from env.env import Env
from cocotb.triggers import ClockCycles

from sequence.seq import PositiveSeq, list_operation


@pyuvm.test()
class PositiveTest(uvm_test):
    def build_phase(self):
        self.env :Env = Env.create("env", self)
        self.nb_instr_per_type = 100

    async def run_phase(self):
        self.env.scoreboard.nb_instruction_expected = self.nb_instr_per_type * len(list_operation)
        self.logger.debug("Start run_phase")
        self.raise_objection()
        seqr = ConfigDB().get(self, "", "SEQR")
        seq = PositiveSeq("seq", nb=self.nb_instr_per_type)
        await seq.start(seqr)
        while self.env.driver.trans_in_progress > 0:
            self.logger.info(f"transaction in progress {self.env.driver.trans_in_progress}")
            await self.env.clk_agent.WaitOutputSamplingTime()
        await ClockCycles(cocotb.top.clk, 2)  # to do last transaction
        self.drop_objection()

    # def end_of_elaboration_phase(self):
    #     self.set_logging_level_hier(INFO)
