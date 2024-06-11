import enum

# BIT 0 Byte operation
# BIT 1 Double Byte operation
# BIT 2 Word operation
# BIT 3 READ/WRITE operation
# BIT 4 UNSIGNED operation
@enum.unique
class LSUOps(enum.IntEnum):
    """Operation for the DUT"""
    LB = 1
    LH = 2
    LW = 4
    LBU = 0x11
    LHU = 0x12
    SB = 0x9
    SH = 0xA
    SW = 0xC

@enum.unique
class HTRANS_TYPE(enum.IntEnum):
    IDLE = 0
    BUSY = 1
    NONSEQUENTIAL = 2
    SEQUENTIAL = 3