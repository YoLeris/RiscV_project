import enum
from pyuvm import *
from cocotb.types import LogicArray, Logic
from cocotb.types.range import Range
import random
    
def convertLogicArrayToSignedInt(val :LogicArray):
    if val[31] == Logic('1'):
        val = LogicArray(val[31:0].integer - 1, Range(31, 'downto', 0))
        val = ~val
        return - int(val[31:0].integer)
    return int(val[31:0].integer)


@enum.unique
class AluOps(enum.IntEnum):
    """Operation for the ALU"""
    ADD = 0 
    SUB = 1
    AND = 2
    OR  = 3
    XOR = 4
    SLL = 5
    SRL = 6
    SRA = 7
    SLT = 8
    SLTU = 9
    

class AluSeqItem(uvm_sequence_item):

    def __init__(self, name, word_a=0, word_b=0, operation:AluOps=AluOps.ADD):
        super().__init__(name)
        self.operation :AluOps = operation
        self.word_a = word_a
        self.word_b = word_b
        self.output = None
    
    def randomize(self):
        self.word_a = random.getrandbits(32)
        self.word_b = random.getrandbits(32)
        self.operation = random.choice(list(AluOps))
    
    def __repr__(self) -> str:
        s = f"AluSeqItem({self.name}, word_a=0x{self.word_a:02x}, word_b=0x{self.word_b:02x}, operation={self.operation.value})"
        return s
    
    def __eq__(self, other):
        return self.word_a == other.word_a and self.word_b == other.word_b and self.operation == other.operation 

    def __str__(self):
        return f"{self.get_name()} : 0x{self.word_a:02x} {self.operation.name} 0x{self.word_b:02x}"


def alu_prediction(tr :AluSeqItem):
    shift_word = LogicArray(tr.word_a, Range(31, 'downto', 0))
    shift_value = tr.word_b & 31
    expected = LogicArray(0, Range(31, 'downto', 0))
    val = 0
    if tr.operation == AluOps.ADD:
        val = tr.word_a + tr.word_b
    if tr.operation == AluOps.SUB:
        val = tr.word_a - tr.word_b
    if tr.operation == AluOps.AND:
        val = tr.word_a & tr.word_b
    if tr.operation == AluOps.OR:
        val = tr.word_a | tr.word_b
    if tr.operation == AluOps.XOR:
        val = tr.word_a ^ tr.word_b
    if tr.operation == AluOps.SLT:
        a = convertLogicArrayToSignedInt(LogicArray(tr.word_a, Range(31, 'downto', 0)))
        b = convertLogicArrayToSignedInt(LogicArray(tr.word_b, Range(31, 'downto', 0)))
        if a < b:
            val = 1
    if tr.operation == AluOps.SLTU:
        val = tr.word_a < tr.word_b
    expected = LogicArray(val, Range(32, 'downto', 0))
    if tr.operation == AluOps.SLL:
        expected[31:shift_value] = shift_word[31-shift_value:0]
    if tr.operation == AluOps.SRL:
        expected[31-shift_value:0] = shift_word[31:shift_value]
    if tr.operation == AluOps.SRA:
        expected[31-shift_value:0] = shift_word[31:shift_value]
        for i in range(31, shift_value):
            expected[i] = shift_word[31]
    return int(expected[31:0].integer)
