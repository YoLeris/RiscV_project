from pyuvm import *
from tests.positive_test import PositiveTest

@cocotb.test()
async def test_alu(dut):
    await uvm_root().run_test(PositiveTest)