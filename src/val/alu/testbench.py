from pyuvm import *

from env.alu_bfm import AluBfm
from tests.alu_random_test import *
from cocotb.clock import Clock
import cocotb

CLOCK = 10

# @cocotb.test()
async def test_alu(dut):
    # bfm = AluBfm(dut)
    # ConfigDB().set(None, "*", "BFM", bfm)
    # await bfm.startup_bfms()
    uvm_report_object.set_default_logging_level(PYUVM_DEBUG)
    # cocotb.start_soon(Clock(dut.clk, CLOCK, units="ns").start())
    await uvm_root().run_test("AluRandomTest")