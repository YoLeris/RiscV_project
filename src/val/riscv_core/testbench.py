from pyuvm import *
from tests.base_test import BaseTest

@cocotb.test()
async def test_alu(dut):
    await uvm_root().run_test(BaseTest)