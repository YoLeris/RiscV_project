from pyuvm import *
# from tests.base_test import BaseTest
from tests.instr_testing_test import AndiInstructionTest, AllInstructionTest

@cocotb.test()
async def test_alu(dut):
    # await uvm_root().run_test(AndiInstructionTest)
    await uvm_root().run_test(AllInstructionTest)