from pyuvm import *
from .alu_bfm import AluOps, alu_prediction
from sequence.alu_seq_item import AluSeqItem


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
        self.logger.error = CallCounted(self.logger.error)
        self.passing_tr = 0

    def connect_phase(self):
        self.cmd_get_port.connect(self.cmd_fifo.get_export)
        self.result_get_port.connect(self.result_fifo.get_export)

    def check_phase(self):
        prev_result = None
        prev_cmd = None
        while self.result_get_port.can_get():
            _, actual_result = self.result_get_port.try_get()
            cmd_success, cmd = self.cmd_get_port.try_get()
            if not cmd_success:
                self.logger.critical(f"result {actual_result} had no command")
            else:
                tr :AluSeqItem = cmd
                predicted_result = alu_prediction(tr)
                if predicted_result == actual_result:
                    if prev_result != actual_result or prev_cmd != tr:
                        self.passing_tr += 1
                        # self.logger.info(f"PASSED: 0x{tr.word_a:02x} {tr.operation.name} 0x{tr.word_b:02x} ="
                        #                 f" 0x{actual_result:04x}")
                else:
                    self.logger.error(f"FAILED: 0x{tr.word_a:02x} {tr.operation.name} 0x{tr.word_b:02x} "
                                      f"= 0x{actual_result:04x} "
                                      f"expected 0x{predicted_result:04x}")
                prev_cmd = tr
                prev_result = actual_result
    
    def report_phase(self):
        super().report_phase()
        self.logger.info(f"Passing transactions checked by the scoreboard : {self.passing_tr}")
        assert self.logger.error.counter == 0, f"Number of errors triggerred in scoreboard checkout : {self.logger.error.counter}"
