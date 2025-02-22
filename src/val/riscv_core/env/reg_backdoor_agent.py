import cocotb
from pyuvm import *
from common.agents.clk_agent import ClockAgent


class RegisterBackdoorAgent(uvm_component): 
    def __init__(self, name, parent, dut):
        super().__init__(name, parent)
        self.dut = dut  # Take the path to register_bank
        self.clk_agent :ClockAgent = None
    
    def connect_phase(self):
        super().connect_phase()
        if self.clk_agent is None:
            raise TypeError(f"Clock agent was not passed to {self.get_name()}")

    #TODO Refactor to use Register class instead
    def write_reg(self, reg_num, value):
        self.logger.debug(f"Writing to register {reg_num} value {value}")
        # await self.clk_agent.WaitDrivingTime()
        self.dut.register_array[reg_num].value = value
    

    def read_reg(self, reg_num) -> int:
        # await self.clk_agent.WaitOutputSamplingTime()
        return int(self.dut.register_array[reg_num].value)