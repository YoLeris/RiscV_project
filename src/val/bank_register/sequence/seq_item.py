from pyuvm import *

import random


class SeqItem(uvm_sequence_item):

    def __init__(self, name, i_rd_a=0, i_rd_b=0, i_wr=0, w_wr=0, wr_en=0):
        super().__init__(name)   
        self.i_rd_a = i_rd_a
        self.i_rd_b = i_rd_b
        self.w_rd_a = None   
        self.w_rd_b = None    
        self.i_wr   = i_wr
        self.w_wr   = w_wr
        self.wr_en  = wr_en
    
    def randomize(self): 
        self.i_rd_a = random.getrandbits(5)
        self.i_rd_b = random.getrandbits(5)
        self.i_wr   = random.getrandbits(5)
        self.w_wr   = random.getrandbits(32)
        self.wr_en  = random.getrandbits(1)
    
    def __repr__(self) -> str:
        if self.w_rd_a is None or self.w_rd_b is None:
            s = f"SeqItem({self.name}, i_rd_a={self.i_rd_a}, i_rd_b={self.i_rd_b}, i_wr={self.i_wr}, w_wr=0x{self.w_wr:02x}, wr_en={self.wr_en}) "
        else:
            s = f"SeqItem({self.name}, i_rd_a={self.i_rd_a}, i_rd_b={self.i_rd_b}, i_wr={self.i_wr}, w_wr=0x{self.w_wr:02x}, wr_en={self.wr_en}, w_rd_a=0x{self.w_rd_a:02x}, w_rd_b=0x{self.w_rd_b:02x}) "
        return s
    
    def __eq__(self, other):
        return True

    def __str__(self):
        if self.w_rd_a is None or self.w_rd_b is None:
            s = f"{self.get_name()} Read index {self.i_rd_a} and {self.i_rd_b}."
            if self.wr_en:
                s += f" Write : reg[{self.i_wr}] = 0x{self.w_wr:02x}"
        else:
            s = f"{self.get_name()} Read A : reg[{self.i_rd_a}] = 0x{self.w_rd_a:02x}" \
                f"Read B : reg[{self.i_rd_b}] = 0x{self.w_rd_b:02x}"
            if self.wr_en:
                s += f" Write : reg[{self.i_wr}] = 0x{self.w_wr:02x}"
        return s