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
        self.input_driving_ratio = 0.2 # ratio when input are driven
        self.t_next_rising_edge = get_sim_time(units="step") + get_sim_steps(self.period, units=self.units)
        self.t_next_falling_edge = get_sim_time(units="step") + get_sim_steps(self.period, units=self.units) * 1.5
        self.t_next_input_driving_time = self.t_next_rising_edge + get_sim_steps(self.period * self.input_driving_ratio, units=self.units)
        self.t_previous_input_sampling_time = 0
        self.t_previous_output_sampling_time = 0
        self.t_previous_driving_time = 0

    async def run_phase(self):
        self.set_logging_level_hier(INFO)
        await cocotb.start(self.run_clock())
        await cocotb.start(self.update_input_driving_time())
        self.clk_vif.rst = 1
        await self.WaitClockCycle(1)
        await Timer(3, units='ns')
        self.clk_vif.rst = 0
    
    async def update_input_driving_time(self):
        await RisingEdge(self.clk_vif.getClockSignal())
        t = self.period * self.input_driving_ratio
        self.t_next_input_driving_time = get_sim_time(units="step") + get_sim_steps(t, units=self.units)
        await Timer(t, units=self.units)
        while True:
            self.t_next_input_driving_time = get_sim_time(units="step") + get_sim_steps(self.period, units=self.units)
            await Timer(self.period, units=self.units)


    async def run_clock(self):
        #TODO Add a way to start clock on high.
        self.clk_vif.clk = 0
        downTime = (1 - self.clk_ratio) * self.period
        upTime = self.clk_ratio * self.period
        while True:
            await Timer(downTime, units=self.units)
            self.logger.debug(f"Clock Rising edge : {get_sim_time(units='step')}")
            self.clk_vif.clk = 1
            self.t_next_rising_edge = get_sim_time(units="step") + get_sim_steps(self.period, units=self.units)
            await Timer(upTime, units=self.units)
            self.logger.debug(f"Clock Falling edge : {get_sim_time(units='step')}")
            self.clk_vif.clk = 0
            self.t_next_falling_edge = get_sim_time(units="step") + get_sim_steps(self.period, units=self.units)
            
    async def WaitClockCycle(self, cycle):
        await RisingEdge(self.clk_vif.getClockSignal())
        for _ in range(cycle):
            await RisingEdge(self.clk_vif.getClockSignal())
        
    async def WaitOutputSamplingTime(self):
        # await RisingEdge(self.clk_vif.getClockSignal())
        self.logger.debug(f"WaitOutputSamplingTime ({get_sim_time(units='step')}): next rising edge = {self.t_next_rising_edge}, previous output sampling time = {self.t_previous_output_sampling_time}")
        if self.t_next_rising_edge - self.t_previous_output_sampling_time < 2:
            timeToWait = self.t_next_rising_edge - self.t_previous_output_sampling_time + 1
            await Timer(timeToWait, units="step")
        timeToWait = self.t_next_rising_edge - get_sim_time(units="step") - 1
        if timeToWait < 0 and self.t_next_rising_edge == get_sim_time(units="step"):
            timeToWait += get_sim_steps(self.period, units=self.units) - 1
        self.logger.debug(f"WaitOutputSamplingTime ({get_sim_time(units='step')}): time to wait = {timeToWait}")
        await Timer(timeToWait, units="step")
        self.t_previous_output_sampling_time = get_sim_time(units="step")
        
    async def WaitInputSamplingTime(self):
        if self.t_next_rising_edge - self.t_previous_input_sampling_time < 2:
            timeToWait = self.t_next_rising_edge - self.t_previous_input_sampling_time + 1
            await Timer(timeToWait, units="step")
        timeToWait = self.t_next_rising_edge - get_sim_time(units="step")
        await Timer(timeToWait, units="step")
        self.t_previous_input_sampling_time = get_sim_time(units="step")
        
    async def WaitDrivingTime(self):
        if self.t_previous_driving_time == 0:
            await RisingEdge(self.clk_vif.getClockSignal())
            self.t_previous_driving_time = get_sim_time(units="step")
        if self.t_next_input_driving_time - self.t_previous_driving_time < 2:
            timeToWait = self.t_next_input_driving_time - self.t_previous_driving_time + 1
            await Timer(timeToWait, units="step")
        timeToWait = self.t_next_input_driving_time - get_sim_time(units="step")
        await Timer(timeToWait, units="step")
        self.t_previous_driving_time = get_sim_time(units="step")
        
    async def RisingEdge(self):
        await RisingEdge(self.clk_vif.getClockSignal())
