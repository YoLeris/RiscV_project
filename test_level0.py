# test_level0.py 

import cocotb
from cocotb.triggers import Timer


@cocotb.test()
async def my_first_test(dut):
    """Try accessing the design."""

    for cycle in range(10):
        dut.clk.value = 0
        await Timer(1, units="ns")
        dut.clk.value = 1
        await Timer(1, units="ns")

    dut._log.info("word_output is %s", dut.word_output.value)
    assert dut.word_output.value[0] == 0, "word_output[0] is not 0!"