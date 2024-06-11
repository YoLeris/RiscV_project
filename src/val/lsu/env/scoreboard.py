from pyuvm import *
from sequence.seq_item import SeqItem
from .ops import LSUOps


class CallCounted:
    """Decorator to determine number of calls for a method"""

    def __init__(self,method):
        self.method=method
        self.counter=0

    def __call__(self,*args,**kwargs):
        self.counter+=1
        return self.method(*args,**kwargs)
    

class Scoreboard(uvm_component):

    def __init__(self, name, parent, nb_instruction_expected=1):
        super().__init__(name, parent)
        self.nb_instruction_expected = nb_instruction_expected

    def build_phase(self):
        self.tr_fifo = uvm_tlm_analysis_fifo("tr_fifo", self)
        self.tr_get_port = uvm_get_port("tr_get_port", self)
        self.tr_export = self.tr_fifo.analysis_export
        self.logger.error = CallCounted(self.logger.error)  # Can use a simple counter instead
        self.passing_tr = 0
        self.failing_tr = 0

    def connect_phase(self):
        self.tr_get_port.connect(self.tr_fifo.get_export) 
    
    def prediction(self, tr :SeqItem):
        self.logger.info(f"{tr}")
        results :SeqItem = tr.clone()
        self.logger.info(f"{results}")
        self.logger.info(f"tb_addr type : {type(results.tb_addr)}\t~3 type : {type(~3)}")
        results.bus_addr = results.tb_addr & (~(3))
        if results.operation == LSUOps.LW:
            results.tb_data = results.bus_data
        elif results.operation == LSUOps.LHU or (results.operation == LSUOps.LH):
            data = results.bus_data
            if results.tb_addr & 0x2 == 0x2:
                data = results.bus_data >> 16
            results.tb_data = data & 0xffff
            if results.operation == LSUOps.LH:
                if data & 0x8000 == 0x8000:
                    results.tb_data |= 0xffff0000
        elif results.operation == LSUOps.LBU or (results.operation == LSUOps.LB):
            shift = results.tb_addr & 0x3
            data = results.bus_data >> (shift * 8)
            results.tb_data = data & 0xff
            if results.operation == LSUOps.LB:
                if data & 0x80 == 0x80:
                    results.tb_data |= 0xffffff00
        elif results.operation == LSUOps.SW:
            results.bus_data = results.tb_data
            results.bus_strb = 0xf
        elif results.operation == LSUOps.SH:
            shift = results.tb_addr & 0x2
            results.bus_data = (results.tb_data & 0xffff) << (shift * 8)
            results.bus_strb = 0x3 << shift
        elif results.operation == LSUOps.SB:
            shift = results.tb_addr & 0x3
            results.bus_data = (results.tb_data & 0xff) << (shift * 8)
            results.bus_strb = 0x1 << shift
            

        return results

    async def run_phase(self):
        self.logger.info("Start run_phase")
        while True:
            tr = await self.tr_get_port.get()
            predicted_result = self.prediction(tr)
            # try:
            if predicted_result == tr:
                self.passing_tr += 1
                self.logger.info(f"PASSED: {tr}")
            else:
                self.logger.error(f"FAILED: \n" \
                                f"    expected transaction : {predicted_result}\n" \
                                f"    received transaction : {tr}")  

    def report_phase(self):
        super().report_phase()
        self.logger.info(f"Passing transactions checked by the scoreboard : {self.passing_tr}")
        assert self.logger.error.counter == 0, f"Number of errors triggerred in scoreboard checkout : {self.logger.error.counter}"
        if self.nb_instruction_expected > 0:
            assert self.nb_instruction_expected == (self.passing_tr + self.logger.error.counter), f"Incorrect number of instructions received by the scoreboard : {self.passing_tr + self.logger.error.counter}. Expecting {self.nb_instruction_expected} instructions."

