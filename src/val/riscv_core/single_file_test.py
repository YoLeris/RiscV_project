from pyuvm import *
# from tests.base_test import BaseTest
from tests.program_test import ProgramTest
import os

@cocotb.test()
async def test_program(dut):
    test_dir = "riscv_software_tests/output/rv32ui"
    print(f'Testname retrieved from environment variable: {os.environ.get("TESTNAME", "Not set")}')
    print(f'Test_path retrieved from environment variable: {os.environ.get("TEST_PATH", "Not set")}')
    await uvm_root().run_test(ProgramTest)

    