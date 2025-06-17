from pyuvm import *
import pyuvm
from env.env import Env
from cocotb.triggers import ClockCycles, Timer

from sequence.seq import Seq


@pyuvm.test()
class BaseTest(uvm_test):
    def __init__(self, name, parent, timeout = 50000):
        super().__init__(name, parent)
        self.timeout = timeout
    
    def build_phase(self):
        self.env = Env.create("env", self)

    async def run_phase(self):
        self.logger.debug("Start run_phase")
        cocotb.start_soon(self.timeout_checker())

    def end_of_elaboration_phase(self):
        self.set_logging_level_hier(DEBUG)
    
    async def timeout_checker(self):
        await Timer(self.timeout, units="ns")
        self.logger.fatal(f"Timeout ({self.timeout} ns) reached by the simulation. Killing simulation.")
        assert 0, f"Timeout ({self.timeout} ns) reached by the simulation. Killing simulation."
        self.env.end_mon.result = 2
        self.drop_objection()
