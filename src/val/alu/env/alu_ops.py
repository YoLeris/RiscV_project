import enum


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