from pyuvm import *
from env.ops import LSUOps

import random
import copy

lsu_ops = [LSUOps.LB, LSUOps.LBU, LSUOps.LH, LSUOps.LHU, LSUOps.LW, LSUOps.SB, LSUOps.SH, LSUOps.SW]

class SeqItem(uvm_sequence_item):

    def __init__(self, name):
        super().__init__(name)
        self.tb_addr :int = None
        self.bus_addr :int = None
        self.bytes = None
        self.write_op :bool = None
        self.sign_extension :bool = None
        self.operation :LSUOps = 0
        self.tb_data :int = None
        self.bus_data :int = None
        self.bus_strb :int = None
        self.bus_hresp :int = None
        self.done :bool= None
        self.exception :bool = None
    
    def randomize(self):
        if self.operation == 0:
            self.operation = random.choice(lsu_ops)
        self.bytes = 0 if (self.operation & 1) else 1 if (self.operation & 2) else 2 if (self.operation & 4) else random.getrandbits(2)
        self.write_op = 1 if self.operation & 8 else 0
        self.sign_extension = 0 if self.operation & 16 else 1
        self.tb_addr = random.getrandbits(32)
        if self.bytes == 2:
            self.tb_addr &= (~(3))
        if self.bytes == 1:
            self.tb_addr &= (~(1))
        self.tb_data = random.getrandbits(32)
    
    def __repr__(self) -> str:
        s = f"SeqItem({self.name}, addr={self.tb_addr}, OP={self.operation}, data={self.tb_data})"
        return s
    
    def calculate_operation(self):
        op = 0
        if self.bytes == 0:
            op |= 1
        elif self.bytes == 1:
            op |= 2
        elif self.bytes == 2:
            op |= 4
        if self.sign_extension == 0:
            op |= 16
        if self.write_op == 1:
            op |= 8
        self.operation = LSUOps(op)
    
    def clone(self):
        # new :SeqItem = SeqItem(self.get_name())
        # new.copy(self)
        # new.tb_addr = self.tb_addr
        # new.operation = self.operation
        # new.bus_hresp = self.bus_hresp
        # new.write_op = self.write_op
        new = copy.deepcopy(self)
        return new
    
    def __eq__(self, other):
        return \
            self.tb_addr == other.tb_addr and \
            self.bus_addr == other.bus_addr and \
            self.operation == other.operation and \
            self.tb_data == other.tb_data and \
            self.bus_data == other.bus_data and \
            self.bus_strb == other.bus_strb
            
    def __str__(self):
        add_s = f'0x{self.tb_data:08X} ' if self.tb_data is not None else ""
        add_s += f'out:0x{self.bus_data:08X} ' if self.bus_data is not None else ""
        return f"{self.get_name()} : {self.operation} 0x{self.tb_addr:08X} {add_s}"