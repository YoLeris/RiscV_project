from pyuvm import *
# from .bfm import prediction
from sequence.riscv_instruction_base import RiscVInstruction
from sequence.riscv_instruction_seq_item import RiscVInstructionSeqItem
from env.alu_pkg import AluOps, alu_prediction, AluSeqItem
from cocotb.types import LogicArray
from cocotb.types.range import Range

class CallCounted:
    """Decorator to determine number of calls for a method"""

    def __init__(self,method):
        self.method=method
        self.counter=0

    def __call__(self,*args,**kwargs):
        self.counter+=1
        return self.method(*args,**kwargs)
    

# def alu_prediction(tr :AluSeqItem):
#     shift_word = LogicArray(tr.word_a, Range(31, 'downto', 0))
#     shift_value = tr.word_b & 31
#     expected = LogicArray(0, Range(31, 'downto', 0))
#     val = 0
#     if tr.operation == AluOps.ADD:
#         val = tr.word_a + tr.word_b
#     if tr.operation == AluOps.SUB:
#         val = tr.word_a - tr.word_b
#     if tr.operation == AluOps.AND:
#         val = tr.word_a & tr.word_b
#     if tr.operation == AluOps.OR:
#         val = tr.word_a | tr.word_b
#     if tr.operation == AluOps.XOR:
#         val = tr.word_a ^ tr.word_b
#     expected = LogicArray(val, Range(32, 'downto', 0))
#     if tr.operation == AluOps.SLL:
#         expected[31:shift_value] = shift_word[31-shift_value:0]
#     if tr.operation == AluOps.SRL:
#         expected[31-shift_value:0] = shift_word[31:shift_value]
#     if tr.operation == AluOps.SRA:
#         expected[31-shift_value:0] = shift_word[31:shift_value]
#         for i in range(31, shift_value):
#             expected[i] = shift_word[31]
#     return int(expected[31:0].integer)
def getAluOps(instr :RiscVInstruction):
    match instr.name:
        case "AND":
            return AluOps.AND
        case "OR":
            return AluOps.OR


class Scoreboard(uvm_component):

    def __init__(self, name, parent):
        super().__init__(name, parent)

    def build_phase(self):
        self.tr_fifo = uvm_tlm_analysis_fifo("tr_fifo", self)
        self.tr_get_port = uvm_get_port("tr_get_port", self)
        self.tr_export = self.tr_fifo.analysis_export
        self.logger.error = CallCounted(self.logger.error)  # Can use a simple counter instead
        self.passing_tr = 0
        self.file = open("instruction_tested.log", "w")

    def connect_phase(self):
        self.tr_get_port.connect(self.tr_fifo.get_export)
    
    def prediction(self, tr :RiscVInstructionSeqItem):
        # self.logger.info(tr)
        results :RiscVInstructionSeqItem = tr.clone()
        #TODO Change for instruction other than R type
        word_a = int(results.writeReg[0].val)
        word_b = int(results.writeReg[1].val)
        temp_tr :AluSeqItem = AluSeqItem("temp_tr", word_a, word_b, getAluOps(results.rv_instr))
        results.resultReg.val = alu_prediction(temp_tr)
        return results
    
    async def run_phase(self):
        self.logger.info("Start run_phase")
        while True:
            tr = await self.tr_get_port.get()
            predicted_result = self.prediction(tr)
            if predicted_result == tr:
                self.passing_tr += 1
                self.logger.info(f"PASSED: {tr}")
                self.file.write(f"PASSED: {tr}\n")
            else:
                self.logger.error(f"FAILED: \n" \
                                  f"    expected transaction : {predicted_result}\n" \
                                  f"    received transaction : {tr}")  
                self.file.write(f"FAILED: {tr}\tIncorrect output register : 0x{predicted_result.resultReg.val:08X}\n")
                  
    def report_phase(self):
        super().report_phase()
        self.logger.info(f"Passing transactions checked by the scoreboard : {self.passing_tr}")
        assert self.logger.error.counter == 0, f"Number of errors triggerred in scoreboard checkout : {self.logger.error.counter}"
        self.file.close()
