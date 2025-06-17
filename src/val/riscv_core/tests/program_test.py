import os

from pyuvm import *
import pyuvm
from env.env import Env
from cocotb.triggers import ClockCycles, Timer
from tests.base_test import BaseTest
import os

from sequence.instr_testing_seq import AllInstructionTestingSeq, InstructionTestingSeq
from sequence.riscv_instruction_seq_item import available_RVinstr


@pyuvm.test()
class ProgramTest(BaseTest):
    def __init__(self, name, parent):
        super().__init__(f"{name}", parent)
        self.nb_instr_per_type = 100
        self.test_name = os.getenv("TESTNAME", 'riscv32_p_simple')
        self.test_path = os.getenv("TEST_PATH", f"riscv_software_tests/output/rv32ui/{self.test_name}.bin")

    def build_phase(self):
        self.env = Env("env", self, load_program=True)
        self.logger.info(f"Current dir is {os.path.abspath(os.path.curdir)}")
        self.env.binfile = self.test_path
        # self.env.binfile = os.path.join(os.path.abspath(os.path.curdir), f'{self.test_name}.bin')
        # self.env.binfile = os.path.join(os.path.abspath(os.path.curdir), 'program.bin')
    
    def connect_phase(self):
        super().connect_phase()
        self.env.end_mon.test_name = self.test_name

    def end_of_elaboration_phase(self):
        self.set_logging_level_hier(INFO)

    async def run_phase(self):
        self.logger.debug("Start run_phase")
        self.raise_objection()
        cocotb.start_soon(super().run_phase())
        # Infinite loop, will get out thanks to the timeout of BaseTest
        self.env.binfile = os.path.join(os.path.abspath(os.path.curdir), 'program.bin')
        while self.env.end_mon.test_running:
            await Timer(10, units="ns")
        
            # self.logger.info("In while loop")
        self.drop_objection()
