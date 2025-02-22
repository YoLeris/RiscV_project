from pyuvm import *
from env.ops import LSUOps
from common.agents.ahb_manager_agent import AHBTransfer

import random
import copy

lsu_ops = [LSUOps.LB, LSUOps.LBU, LSUOps.LH, LSUOps.LHU, LSUOps.LW, LSUOps.SB, LSUOps.SH, LSUOps.SW]

class SeqItem(uvm_sequence_item):

    def __init__(self, name):
        super().__init__(name)
        self.tb_addr :int = None
        self.bytes = None
        self.write_op :bool = None
        self.sign_extension :bool = None
        self.operation :LSUOps = 0
        self.tb_data :int = None
        self.done :bool= None
        self.exception :bool = None
        self.bus :AHBTransfer = None
    
    def randomize(self):
        if self.operation == 0:
            self.operation = random.choice(lsu_ops)
        self.bytes = 0 if (self.operation & 1) else 1 if (self.operation & 2) else 2 if (self.operation & 4) else random.getrandbits(2)
        self.write_op = 1 if self.operation & 8 else 0
        self.sign_extension = 0 if self.operation & 16 else 1
        self.tb_addr = random.getrandbits(32)
        # if self.bytes == 2:
        self.tb_addr &= (~(3))
        # if self.bytes == 1:
        #     self.tb_addr &= (~(1))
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
        new = copy.deepcopy(self)
        return new
    
    def __eq__(self, other):
        return \
            self.tb_addr == other.tb_addr and \
            self.operation == other.operation and \
            self.tb_data == other.tb_data and \
            self.bus == other.bus
            
    def __str__(self):
        return f"{self.get_name()} : {self.operation} {'Write' if self.write_op else 'Read'} of {2**self.bytes}B {'signed' if self.sign_extension else 'unsigned'} @0x{self.tb_addr:08X} tb_data 0x{self.tb_data:08X} bus : {self.bus}"