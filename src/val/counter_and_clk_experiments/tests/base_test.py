from pyuvm import *
import pyuvm
from env.env import Env
from cocotb.triggers import Timer, RisingEdge, FallingEdge
# from cocotb.triggers import ClockCycles

from sequence.seq import ResetSeq
import random


@pyuvm.test()
class BaseTest(uvm_test):
    def build_phase(self):
        self.env :Env = Env.create("env", self)

    async def run_phase(self):
        self.logger.debug("Start run_phase")
        self.raise_objection()
        await FallingEdge(self.env.clk_agent.clk_vif.getResetSignal())
        await self.env.clk_agent.WaitClockCycle(random.randrange(10, 100))
        seq = ResetSeq.create("seq")
        await seq.start(self.env.seqr)
        await self.env.clk_agent.WaitClockCycle(10)
        await Timer(random.randint(1,1000000), units='ps')
        self.env.clk_agent.clk_vif.rst = 1
        await Timer(random.randint(1,10000), units='ps')
        self.env.clk_agent.clk_vif.rst = 0
        await self.env.clk_agent.WaitClockCycle(20)
        self.drop_objection()

    def end_of_elaboration_phase(self):
        self.set_logging_level_hier(DEBUG)
