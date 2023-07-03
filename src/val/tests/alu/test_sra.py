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
RATIO_IMMEDIATE = 0.5   # Pourcentage of the number of immediate for the value of the shift.

@cocotb.test()
async def sra_op_test(dut):
    """Try accessing the design."""

    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())

    # Reset DUT
    dut.rst.value = 1
    for _ in range(3):
        await RisingEdge(dut.clk)
        await Timer(0.1, units="ns")
        assert dut.word_output.value == 0, f"Reset value incorrect : {dut.word_output.value}, expecting 0"
    dut.rst.value = 0

    expected = BinaryValue(n_bits=32, bigEndian=False)
    for _ in range(NUM_TEST):
        # await FallingEdge(dut.clk)
        a = random.getrandbits(32)
        b = random.getrandbits(32)
        shift_value = b & 0x1f
        if random.random() < RATIO_IMMEDIATE:
            b = shift_value
        expected = LogicArray(0, Range(31, 'downto', 0))
        expected[31-shift_value:0] = LogicArray(a, Range(31, 'downto', 0))[31:shift_value]
        for i in range(31, shift_value):
            expected[i] = LogicArray(a, Range(31, 'downto', 0))[31]
        dut.word_in_a.value = a
        dut.word_in_b.value = b
        dut.operation.value = 7
        await FallingEdge(dut.clk)
        assert dut.word_output.value == BinaryValue(expected.integer, bigEndian=False), f"Output value incorrect : {hex(dut.word_output.value.integer)}, expecting {hex(expected.integer)} a {hex(a)} b {hex(b)}" #BinaryValue(a + b, n_bits=32)}"
 