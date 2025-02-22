import enum

@enum.unique
class HTRANS_TYPE(enum.IntEnum):
    IDLE = 0
    BUSY = 1
    NONSEQUENTIAL = 2
    SEQUENTIAL = 3