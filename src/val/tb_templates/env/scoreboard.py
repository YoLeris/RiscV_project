from pyuvm import *
from .bfm import prediction
from val.tb_templates.sequence.seq_item import SeqItem


class CallCounted:
    """Decorator to determine number of calls for a method"""

    def __init__(self,method):
        self.method=method
        self.counter=0

    def __call__(self,*args,**kwargs):
        self.counter+=1
        return self.method(*args,**kwargs)
    

class AluScoreboard(uvm_component):

    def build_phase(self):
        self.cmd_fifo = uvm_tlm_analysis_fifo("cmd_fifo", self)
        self.result_fifo = uvm_tlm_analysis_fifo("result_fifo", self)
        self.cmd_get_port = uvm_get_port("cmd_get_port", self)
        self.result_get_port = uvm_get_port("result_get_port", self)
        self.cmd_export = self.cmd_fifo.analysis_export
        self.result_export = self.result_fifo.analysis_export
        self.logger.error = CallCounted(self.logger.error)  # Can use a simple counter instead
        self.passing_tr = 0

    def connect_phase(self):
        self.cmd_get_port.connect(self.cmd_fifo.get_export)
        self.result_get_port.connect(self.result_fifo.get_export)

    #TODO Can be reprogrammed to use the run_phase instead. might be preferable if memory issue
    def check_phase(self):
        prev_result = None
        prev_cmd = None
        while self.result_get_port.can_get():
            _, actual_result = self.result_get_port.try_get()
            cmd_success, cmd = self.cmd_get_port.try_get()
            if not cmd_success:
                self.logger.critical(f"result {actual_result} had no command")
            else:
                tr :SeqItem = cmd
                predicted_result = prediction(tr)
                if predicted_result == actual_result:
                    if prev_result != actual_result or prev_cmd != tr:
                        self.passing_tr += 1
                        self.logger.debug(f"PASSED: ")  #TODO Change passing message
                else:
                    self.logger.error(f"FAILED: ")      #TODO Change failing message
                prev_cmd = tr
                prev_result = actual_result
    
    def report_phase(self):
        super().report_phase()
        self.logger.info(f"Passing transactions checked by the scoreboard : {self.passing_tr}")
        assert self.logger.error.counter == 0, f"Number of errors triggerred in scoreboard checkout : {self.logger.error.counter}"
