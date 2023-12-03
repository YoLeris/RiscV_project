from pyuvm import *

import random


class SeqItem(uvm_sequence_item):

    def __init__(self, name):
        super().__init__(name)
        self.output = None
    
    def randomize(self):
        pass
    
    def __repr__(self) -> str:
        s = f"SeqItem({self.name})"
        return s
    
    def __eq__(self, other):
        return True

    def __str__(self):
        return f"{self.get_name()} : "