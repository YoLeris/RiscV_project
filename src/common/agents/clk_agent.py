import cocotb
from pyuvm import *
from cocotb.triggers import Timer, RisingEdge
from cocotb.utils import get_sim_steps, get_sim_time, get_time_from_sim_steps

class ClockInterface:
    def __init__(self) -> None:
        self.__dut = cocotb.top 
        self.__clk = self.__dut.clk       #TODO Modify with the correct clock name
        self.__rst = self.__dut.rst       #TODO Modify with the correct clock name
    
    @property
    def rst(self):
        return self.__rst.value
    
    @rst.setter
    def rst(self, value):
        self.__rst.value = value
    
    @property
    def clk(self):
        return self.__clk.value
    
    @clk.setter
    def clk(self, value):
        self.__clk.value = value
    
    def getClockSignal(self):
        return self.__clk
    
    def getResetSignal(self):
        return self.__clk
    

class ClockAgent(uvm_component):

    def __init__(self, name, parent, period, units="ns"):
        super().__init__(name, parent)
        self.period = period
        self.units = units
        self.clk_vif :ClockInterface = ClockInterface()
        self.clk_ratio = 0.5    #Time the clock spend high
        self.t_next_rising_edge = 0
        self.t_next_falling_edge = 0
    
    async def run_phase(self):
        await cocotb.start(self.run_clock())
        self.clk_vif.rst = 1
        await self.WaitClockCycle(1)
        await Timer(3, units='ns')
        self.clk_vif.rst = 0


    async def run_clock(self):
        #TODO Add a way to start clock on high.
        self.clk_vif.clk = 0
        downTime = (1 - self.clk_ratio) * self.period
        upTime = self.clk_ratio * self.period
        while True:
            await Timer(downTime, units=self.units)
            self.clk_vif.clk = 1
            self.t_next_rising_edge = get_sim_time(units="step") + get_sim_steps(self.period, units=self.units)
            await Timer(upTime, units=self.units)
            self.clk_vif.clk = 0
            self.t_next_falling_edge = get_sim_time(units="step") + get_sim_steps(self.period, units=self.units)
    
    async def WaitClockCycle(self, cycle):
        await RisingEdge(self.clk_vif.getClockSignal())
        for _ in range(cycle):
            await RisingEdge(self.clk_vif.getClockSignal())
    
    async def WaitOutputSamplingTime(self):
        await Timer(self.t_next_rising_edge - get_sim_time(units="step") - 1, units="step")
        self.logger.debug("Output Sampling time")

    async def WaitInputSamplingTime(self):
        await Timer(self.t_next_rising_edge - get_sim_time(units="step"), units="step")
        self.logger.debug("Input Sampling time")

    async def WaitDrivingTime(self):
        await Timer(self.t_next_falling_edge - get_sim_time(units="step"), units="step")
        self.logger.debug("Input Driving time")
