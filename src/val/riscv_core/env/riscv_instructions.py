import enum

#TODO Replace with correct operation if needed.
@enum.unique
class InstrName(enum.IntEnum):
    """Operation for the DUT"""
    LUI = 0
    AUIPC = 1
    JAL = 2
    JALR = 3
    BEQ = 4 
    BNE = 5 
    BLT = 6 
    BGE = 7
    BLTU = 8
    BGEU = 9
    LB = 10
    LH = 11
    LW = 12
    LBU = 13 
    LHU = 14
    SB = 15
    sh = 16
    SW = 17
    ADDI = 18
    SLTI = 19
    SLTIU = 20
    XORI = 21
    ORI = 22
    ANDI = 23
    SLLI = 24
    SRLI = 25
    SRAI = 26
    ADD = 27
    SUB = 28
    ALL = 29
    ALT = 30
    ALTU = 31
    XOR = 32
    ARL = 33
    ARQ = 34
    OR = 35
    AND = 36
    FENCE = 37
    ECALL = 38
    EBREAK = 39

    
