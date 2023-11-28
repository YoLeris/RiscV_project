from pyuvm import *

import random

from env.alu_ops import AluOps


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


class AluSeqOverflowAdd(AluSeqItem):
    def randomize(self):
        super().randomize()
        while self.word_a + self.word_b < 2 ** 32:
            super().randomize()
        self.operation = AluOps.ADD
        
class AluSeqNegativeSub(AluSeqItem):
    def randomize(self):
        super().randomize()
        while self.word_a - self.word_b < 0:
            super().randomize()
        self.operation = AluOps.SUB