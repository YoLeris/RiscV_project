from pyuvm import *
from tests.base_test import BaseTest

@cocotb.test()
async def test_alu(dut):
    uvm_report_object.set_default_logging_level(PYUVM_DEBUG)
    await uvm_root().run_test(BaseTest)