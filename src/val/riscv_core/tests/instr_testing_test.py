from pyuvm import *
import pyuvm
from env.env import Env
from cocotb.triggers import ClockCycles, Timer
from tests.base_test import BaseTest

from sequence.instr_testing_seq import AllInstructionTestingSeq, InstructionTestingSeq
from sequence.riscv_instruction_seq_item import available_RVinstr


@pyuvm.test()
class AllInstructionTest(BaseTest):
    def __init__(self, name, parent):
        super().__init__(f"{name}_all", parent)
        self.nb_instr_per_type = 100

    def build_phase(self):
        self.env = Env("env", self, nb_instruction_expected=len(available_RVinstr) * self.nb_instr_per_type)

    async def run_phase(self):
        self.logger.debug("Start run_phase")
        self.raise_objection()
        cocotb.start_soon(super().run_phase())
        seqr = ConfigDB().get(self, "", "SEQR")
        # seq = AllInstructionTestingSeq.create("seq", nb=self.nb_instr_per_type)
        seq = AllInstructionTestingSeq("seq", nb=self.nb_instr_per_type)
        await seq.start(seqr)
        await ClockCycles(cocotb.top.clk, 4)  # to do last transaction
        self.drop_objection()

    def end_of_elaboration_phase(self):
        self.set_logging_level_hier(INFO)

@pyuvm.test()
class LastInstructionTest(BaseTest):
    def __init__(self, name, parent):
        super().__init__(f"{name}_last", parent)
        self.nb_instr_per_type = 100

    def build_phase(self):
        self.env = Env("env", self, nb_instruction_expected=1 * self.nb_instr_per_type)

    def end_of_elaboration_phase(self):
        self.set_logging_level_hier(INFO)

    async def run_phase(self):
        self.logger.debug("Start run_phase")
        self.raise_objection()
        cocotb.start_soon(super().run_phase())
        seqr = ConfigDB().get(self, "", "SEQR")
        seq = InstructionTestingSeq("seq", instr=available_RVinstr[-1], nb=self.nb_instr_per_type)
        # seq.instr = ANDI
        await seq.start(seqr)
        await ClockCycles(cocotb.top.clk, 4)  # to do last transaction
        self.drop_objection()
