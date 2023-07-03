# test_level0.py 

import cocotb
from cocotb.triggers import Timer
from cocotb.binary import BinaryValue
from cocotb.triggers import RisingEdge
from cocotb.triggers import FallingEdge
from cocotb.clock import Clock
from cocotb.types import Bit,Logic, LogicArray
from cocotb.types.range import Range

import random

NUM_TEST = 10000

@cocotb.test()
async def reset_reg_test(dut):
    """Try accessing the design."""

    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())

    # Reset DUT
    dut.rst.value = 1
    for _ in range(3):
        await RisingEdge(dut.clk)
        await Timer(0.1, units="ns")
        assert dut.rd_reg1_word.value == 0, f"Reset value incorrect : {dut.rd_reg1_word.value}, expecting 0"
        assert dut.rd_reg2_word.value == 0, f"Reset value incorrect : {dut.rd_reg2_word.value}, expecting 0"
    dut.rst.value = 0

    for i in range(32):
        # await FallingEdge(dut.clk)
        expected = LogicArray(0, Range(32, 'downto', 0))
        dut.rd_reg1_index.value = i
        await FallingEdge(dut.clk)
        assert dut.rd_reg1_word.value == BinaryValue(expected[31:0].integer, 
                                                     bigEndian=False), f"Output value incorrect : {hex(dut.rd_reg1_word.value.integer)}, expecting {hex(expected.integer)}"
 