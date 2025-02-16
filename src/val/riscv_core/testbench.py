from pyuvm import *
# from tests.base_test import BaseTest
from tests.instr_testing_test import LastInstructionTest, AllInstructionTest

@cocotb.test()
async def test_last_instr(dut):
    await uvm_root().run_test(LastInstructionTest)

@cocotb.test()
async def test_all_instr(dut):
    await uvm_root().run_test(AllInstructionTest)