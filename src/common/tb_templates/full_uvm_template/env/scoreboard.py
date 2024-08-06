from pyuvm import *
from sequence.seq_item import SeqItem


class CallCounted:
    """Decorator to determine number of calls for a method"""

    def __init__(self,method):
        self.method=method
        self.counter=0

    def __call__(self,*args,**kwargs):
        self.counter+=1
        return self.method(*args,**kwargs)
    

class Scoreboard(uvm_component):

    def __init__(self, name, parent, nb_instruction_expected):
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
        # self.logger.info(tr)
        results :SeqItem = tr.clone()
        results.resultReg.val = 0   #TODO Make the prediction here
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
