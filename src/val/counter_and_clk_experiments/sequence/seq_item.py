from pyuvm import *

import random


class SeqItem(uvm_sequence_item):

    def __init__(self, name, val=1):
        super().__init__(name)
        self.output = None
        self.rst = val
    
    def randomize(self):
        self.rst = random.getrandbits(1)
    
    def __repr__(self) -> str:
        s = f"SeqItem({self.name}, {self.rst})"
        return s
    
    def __eq__(self, other):
        return other.output == self.output and other.rst == self.rst

    def __str__(self):
        return f"{self.get_name()} : {'Reset enable' if self.rst else 'Reset disable'}"