# from typing_extensions import SupportsIndex
from pyuvm import *
from sequence.seq_item import SeqItem
from collections import UserList


class RegisterBank(UserList):
    def __init__(self):
        super().__init__([0 for _ in range(32)])
    
    def insert(self, _):
        raise ValueError("Inserting new value not permitted by RegisterBank")
        
    def append(self, _):
        raise ValueError("Adding new value not permitted by RegisterBank")
    
    def extend(self, _):
        raise ValueError("Extending list is not permitted by RegisterBank")
    
    def __delitem__(self, i) -> None:
        raise ValueError("Deleting value not permitted by RegisterBank")


class CallCounted:
    """Decorator to determine number of calls for a method"""

    def __init__(self,method):
        self.method=method
        self.counter=0

    def __call__(self,*args,**kwargs):
        self.counter+=1
        return self.method(*args,**kwargs)
    

class AluScoreboard(uvm_component):

    def __init__(self, name, parent):
        super().__init__(name, parent)
        self.regBank = RegisterBank()

    def build_phase(self):
        self.tr_fifo = uvm_tlm_analysis_fifo("tr_fifo", self)
        self.tr_get_port = uvm_get_port("tr_get_port", self)
        self.tr_export = self.tr_fifo.analysis_export
        self.logger.error = CallCounted(self.logger.error)  # Can use a simple counter instead
        self.passing_tr = 0

    def connect_phase(self):
        self.tr_get_port.connect(self.tr_fifo.get_export)
    
    def prediction(self, tr :SeqItem):
        # self.logger.info(tr)
        results = tr.clone()
        results.w_rd_a = self.regBank[tr.i_rd_a]
        results.w_rd_b = self.regBank[tr.i_rd_b]
        return results
    
    async def run_phase(self):
        self.logger.info("Start run_phase")
        while True:
            tr = await self.tr_get_port.get()
            predicted_result = self.prediction(tr)
            if tr.wr_en:
                self.regBank[tr.i_wr] = tr.w_wr
            if predicted_result == tr:
                self.passing_tr += 1
                self.logger.debug(f"PASSED: {tr}")
            else:
                self.logger.error(f"FAILED: expected transaction : {predicted_result}" \
                                    f"received transaction : {tr}")
                

                

    # #TODO Can be reprogrammed to use the run_phase instead. might be preferable if memory issue
    # def check_phase(self):
    #     prev_result = None
    #     prev_cmd = None
    #     while self.result_get_port.can_get():
    #         _, actual_result = self.result_get_port.try_get()
    #         cmd_success, cmd = self.cmd_get_port.try_get()
    #         if not cmd_success:
    #             self.logger.critical(f"result {actual_result} had no command")
    #         else:
    #             tr :SeqItem = cmd
    #             predicted_result = prediction(tr)
    #             if predicted_result == actual_result:
    #                 if prev_result != actual_result or prev_cmd != tr:
    #                     self.passing_tr += 1
    #                     self.logger.debug(f"PASSED: ")  #TODO Change passing message
    #             else:
    #                 self.logger.error(f"FAILED: ")      #TODO Change failing message
    #             prev_cmd = tr
    #             prev_result = actual_result
    
    def report_phase(self):
        super().report_phase()
        self.logger.info(f"Passing transactions checked by the scoreboard : {self.passing_tr}")
        assert self.logger.error.counter == 0, f"Number of errors triggerred in scoreboard checkout : {self.logger.error.counter}"
