from pyuvm import *
# from .bfm import prediction
from sequence.riscv_instruction_r import R_typeRiscVInstruction
from sequence.riscv_instruction_i import I_typeRiscVInstruction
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
        case "ADD":
            return AluOps.ADD
        case "SUB":
            return AluOps.SUB
        case "SLL":
            return AluOps.SLL
        case "SRL":
            return AluOps.SRL
        case "SRA":
            return AluOps.SRA
        case "AND":
            return AluOps.AND
        case "OR":
            return AluOps.OR
        case "XOR":
            return AluOps.XOR
        case "ADDI":
            return AluOps.ADD
        case "XORI":
            return AluOps.XOR
        case "ORI":
            return AluOps.OR
        case "ANDI":
            return AluOps.AND
        case "SLLI":
            return AluOps.SLL
        case "SRLI":
            return AluOps.SRL
        case "SRAI":
            return AluOps.SRA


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

    def connect_phase(self):
        self.tr_get_port.connect(self.tr_fifo.get_export)
    
    def prediction(self, tr :RiscVInstructionSeqItem):
        # self.logger.info(tr)
        results :RiscVInstructionSeqItem = tr.clone()
        #TODO Change for instruction other than R type
        word_a = int(results.writeReg[0].val)
        if isinstance(results.rv_instr, R_typeRiscVInstruction):
            word_b = int(results.writeReg[1].val)
        if isinstance(results.rv_instr,I_typeRiscVInstruction):
            if (results.rv_instr.imm & 0x800) == 0x800:     #Immediate are always sign extended
                word_b = results.rv_instr.imm | 0xfffff000
            else:
                word_b = results.rv_instr.imm
        temp_tr :AluSeqItem = AluSeqItem("temp_tr", word_a, word_b, getAluOps(results.rv_instr))
        results.resultReg.val = alu_prediction(temp_tr)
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
                self.file.write(f"FAILED: {tr}\tIncorrect output register : 0x{predicted_result.resultReg.val:08X}\n")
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
