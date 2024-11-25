from pyuvm import *
from sequence.riscv_instruction_seq_item import RiscVInstructionSeqItem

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
        self.file = open("instruction_tested.log", "w")
        self.file.write(f"Test {uvm_root().uvm_test_top.get_name()}\n")
        self.write_started = []

    def connect_phase(self):
        self.tr_get_port.connect(self.tr_fifo.get_export)
    
    def prediction(self, tr :RiscVInstructionSeqItem):
        results :RiscVInstructionSeqItem = tr.clone()
        # Do the prediction
        results.instrTesting.predictOutput()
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
                self.file.write(f"PASSED: {tr}\n")
            else:
                self.logger.error(f"FAILED: \n" \
                                f"    expected transaction : {predicted_result}\n" \
                                f"    received transaction : {tr}")  
                self.file.write(f"FAILED: {tr}\tIncorrect output : {predicted_result.instrTesting.incorrectOutput}\n")
            #     await Timer(1, units='ns')
            # except ValueError as e:
            #     if str(e) == "I/O operation on closed file.":
            #         self.file = open("instruction_tested.log", "a")
            #         self.file.write(f"Test {uvm_root().uvm_test_top.get_name()}\n")
            #     else: 
            #         self.logger.error(f"'{e}'")
            #         raise e
                  
    def report_phase(self):
        super().report_phase()
        self.logger.info(f"Passing transactions checked by the scoreboard : {self.passing_tr}")
        assert self.logger.error.counter == 0, f"Number of errors triggerred in scoreboard checkout : {self.logger.error.counter}"
        self.file.close()
        if self.nb_instruction_expected > 0:
            assert self.nb_instruction_expected == (self.passing_tr + self.logger.error.counter), f"Incorrect number of instructions received by the scoreboard : {self.passing_tr + self.logger.error.counter}. Expecting {self.nb_instruction_expected} instructions."
