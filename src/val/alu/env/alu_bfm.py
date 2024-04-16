from cocotb.triggers import FallingEdge
from cocotb.queue import QueueEmpty, Queue
import cocotb
import enum
from cocotb.types import LogicArray, Logic
from cocotb.types.range import Range
import random

from pyuvm import utility_classes
from sequence.alu_seq_item import AluSeqItem
from env.alu_ops import AluOps


def convertLogicArrayToSignedInt(val :LogicArray):
    if val[31] == Logic('1'):
        val = LogicArray(val[31:0].integer - 1, Range(31, 'downto', 0))
        val = ~val
        return - int(val[31:0].integer)
    return int(val[31:0].integer)


def alu_prediction(tr :AluSeqItem):
    shift_word = LogicArray(tr.word_a, Range(31, 'downto', 0))
    shift_value = tr.word_b & 31
    expected = LogicArray(0, Range(31, 'downto', 0))
    val = 0
    if tr.operation == AluOps.ADD:
        val = tr.word_a + tr.word_b
    if tr.operation == AluOps.SUB:
        val = tr.word_a - tr.word_b
    if tr.operation == AluOps.AND:
        val = tr.word_a & tr.word_b
    if tr.operation == AluOps.OR:
        val = tr.word_a | tr.word_b
    if tr.operation == AluOps.XOR:
        val = tr.word_a ^ tr.word_b
    if tr.operation == AluOps.SLTU:
        val = 1 if tr.word_a < tr.word_b else 0
    if tr.operation == AluOps.SLT:
        v1 = convertLogicArrayToSignedInt(LogicArray(tr.word_a, Range(31, 'downto', 0)))
        v2 = convertLogicArrayToSignedInt(LogicArray(tr.word_b, Range(31, 'downto', 0)))
        val = 1 if v1 < v2 else 0
    expected = LogicArray(val, Range(32, 'downto', 0))
    if tr.operation == AluOps.SLL:
        expected[31:shift_value] = shift_word[31-shift_value:0]
    if tr.operation == AluOps.SRL:
        expected[31-shift_value:0] = shift_word[31:shift_value]
    if tr.operation == AluOps.SRA:
        expected[31-shift_value:0] = shift_word[31:shift_value]
        for i in range(31, shift_value):
            expected[i] = shift_word[31]
    return int(expected[31:0].integer)
    
class AluBfm(metaclass=utility_classes.Singleton):
    def __init__(self) -> None:
        self.dut = cocotb.top
        self.driver_queue = Queue(maxsize=1)
        self.cmd_mon_queue = Queue(maxsize=0)       # Infinite queue
        self.result_mon_queue = Queue(maxsize=0)    # Infinite queue
    
    async def send_op(self, tr :AluSeqItem):
        await self.driver_queue.put(tr)
    
    async def get_cmd(self):
        cmd = await self.cmd_mon_queue.get()
        return cmd

    async def get_result(self):
        result = await self.result_mon_queue.get()
        return result
    
    async def reset(self):
        print("AluBfm enter reset")
        await FallingEdge(self.dut.clk)
        print("AluBfm first falling edge of clock passed")
        self.dut.rst.value = 1
        self.dut.word_in_a.value = 0
        self.dut.word_in_b.value = 0
        self.dut.operation.value = 0
        await FallingEdge(self.dut.clk)
        self.dut.rst.value = 0
        await FallingEdge(self.dut.clk)

    # TODO Rework sampling mechanism to match the one from sunburst design.
    async def driver_bfm(self):
        self.dut.word_in_a.value = 0
        self.dut.word_in_b.value = 0
        self.dut.operation.value = 0
        while True:
            await FallingEdge(self.dut.clk)
            try:
                tr :AluSeqItem = self.driver_queue.get_nowait()
                self.dut.word_in_a.value = tr.word_a
                self.dut.word_in_b.value = tr.word_b
                self.dut.operation.value = tr.operation
            except QueueEmpty:
                pass

    #TODO Fuse both cmd_mon and result_mon together
    async def cmd_mon_bfm(self):
        while True:
            await FallingEdge(self.dut.clk)
            tr = AluSeqItem("cmd_tr", operation=AluOps(int(self.dut.operation.value)),
                            word_a=int(self.dut.word_in_a.value),
                            word_b=int(self.dut.word_in_b.value))
            self.cmd_mon_queue.put_nowait(tr)

    async def result_mon_bfm(self):
        while True:
            await FallingEdge(self.dut.clk)
            self.result_mon_queue.put_nowait(int(self.dut.word_output.value))

    async def startup_bfms(self):
        print("AluBfm enter startup_bfms")
        await self.reset()
        print("AluBfm RESET DONE")
        cocotb.start_soon(self.cmd_mon_bfm())
        cocotb.start_soon(self.result_mon_bfm())
        cocotb.start_soon(self.driver_bfm())