from cocotb.triggers import FallingEdge
from cocotb.queue import QueueEmpty, Queue
import cocotb
from cocotb.types import LogicArray
from cocotb.types.range import Range
import random

from pyuvm import utility_classes
from val.tb_templates.sequence.seq_item import SeqItem


def prediction(tr :SeqItem):
    # Do something with SeqItem
    return tr
    
class Bfm(metaclass=utility_classes.Singleton):
    def __init__(self) -> None:
        self.dut = cocotb.top
        self.driver_queue = Queue(maxsize=1)
        self.cmd_mon_queue = Queue(maxsize=0)       # Infinite queue
        self.result_mon_queue = Queue(maxsize=0)    # Infinite queue
    
    async def send_op(self, tr :SeqItem):
        await self.driver_queue.put(tr)
    
    async def get_cmd(self):
        cmd = await self.cmd_mon_queue.get()
        return cmd

    async def get_result(self):
        result = await self.result_mon_queue.get()
        return result
    
    async def reset(self):
        await FallingEdge(self.dut.clk)
        self.dut.rst.value = 1
        await FallingEdge(self.dut.clk)
        self.dut.rst.value = 0
        await FallingEdge(self.dut.clk)

    # TODO Rework sampling mechanism to match the one from sunburst design.
    async def driver_bfm(self):
        while True:
            await FallingEdge(self.dut.clk)
            try:
                tr :SeqItem = self.driver_queue.get_nowait()
                #TODO Use tr to write signals on dut entry
            except QueueEmpty:
                pass

    #TODO Fuse both cmd_mon and result_mon together
    async def cmd_mon_bfm(self):
        while True:
            await FallingEdge(self.dut.clk)
            tr = SeqItem("cmd_tr")  #TODO Add entry signal sampling
            self.cmd_mon_queue.put_nowait(tr)

    async def result_mon_bfm(self):
        while True:
            await FallingEdge(self.dut.clk)
            self.result_mon_queue.put_nowait(int(self.dut.output.value)) # TODO Replace with output signal sampling

    async def startup_bfms(self):
        print("AluBfm enter startup_bfms")
        await self.reset()
        print("AluBfm RESET DONE")
        cocotb.start_soon(self.cmd_mon_bfm())
        cocotb.start_soon(self.result_mon_bfm())
        cocotb.start_soon(self.driver_bfm())