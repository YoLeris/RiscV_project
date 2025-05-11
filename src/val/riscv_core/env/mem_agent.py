from pyuvm import *
from typing import Dict


class SimpleMemAgent(uvm_component):
    def __init__(self, name, parent):
        super().__init__(name, parent)
        self.__mem :Dict[int, int] = {}
        self.__unalignedAdr = 0
        self.__outOfRangeAdr = 0
        self.__valueAboveMax = 0
        self.__negativeVal = 0
        self.__uninitialiseAdr = 0
        self.__incorrectStrb = 0
        self.__validStrb = [0xf, 0x3, 0xc, 0x1, 0x2, 0x4, 0x8]

    def WriteMemWord(self, addr :int, val, strb):
        if addr & 0x3:
            self.logger.error(f"Address not aligned on 4 Bytes boundaries : {addr:X}")
            self.__unalignedAdr += 1
            raise ValueError(f"Address not aligned on 4 Bytes boundaries : {addr:X}")
        if addr >= 2**32 or addr < 0:
            self.logger.error(f"Address outside of memory boundary : {addr:X}")
            self.__outOfRangeAdr += 1
            raise ValueError(f"Address outside of memory boundary : {addr:X}")
        if val >= 2**32:
            self.logger.warning(f"Value written in memory too big : {val:X}. troncating to 32 bits value.")
            self.__valueAboveMax += 1
            val &= 0xffffffff
        if val < 0:
            self.logger.error(f"Negative value : {val:X}")
            self.__negativeVal += 1
            raise ValueError(f"Negative value : {val:X}")
        if not strb in self.__validStrb:
            self.logger.error(f"Incorrect strobe : {strb:X}")
            self.__incorrectStrb += 1
            raise ValueError(f"Incorrect strobe : {strb:X}")
        mask = 0
        for i in range(4):
            if strb & (1 << i):
                mask |= 0xff << (i * 8)
        try:
            initMemVal = self.__mem[addr]
        except KeyError as e:
            initMemVal = 0
        self.logger.debug(f"Strobe mask generated : 0x{mask:08X}")
        self.__mem[addr] = (val & mask) | (initMemVal & ~mask)
        self.logger.debug(f"Write : @0x{addr:08X} = 0x{(val & mask):08X}")

    def ReadMemWord(self, addr :int) -> int:
        if addr & 0x3:
            self.logger.error(f"Address not aligned on 4 Bytes boundaries : {addr:X}")
            self.__unalignedAdr += 1
            raise ValueError(f"Address not aligned on 4 Bytes boundaries : {addr:X}")
        if addr >= 2**32 or addr < 0:
            self.logger.error(f"Address outside of memory boundary : {addr:X}")
            self.__outOfRangeAdr += 1
            raise ValueError(f"Address outside of memory boundary : {addr:X}")
        try:
            val = self.__mem[addr]
        except KeyError:
            self.logger.warning(f"Accessing unitialize Address : {addr:08X}")
            self.__uninitialiseAdr += 1
            val = 0
        self.logger.debug(f"Read : @0x{addr:08X} = 0x{val:08X}")
        return val

    def report_phase(self):
        super().report_phase()
        error = 0
        if self.__unalignedAdr != 0 or self.__outOfRangeAdr != 0 or self.__negativeVal != 0 or self.__incorrectStrb != 0:
            self.logger.error(f"Number of Errors"
                              f"\n\tUnaligned address    : {self.__unalignedAdr}"
                              f"\n\tOut of range address : {self.__outOfRangeAdr}"
                              f"\n\tNegative value       : {self.__negativeVal}"
                              f"\n\tIncorrect strobe     : {self.__incorrectStrb}")
            error = 1
        self.logger.warning(f"Number of Warnings"
                            f"\n\tUninitialised address : {self.__uninitialiseAdr}"
                            f"\n\tValue above maximum word value : {self.__valueAboveMax}")
        assert error == 0
        
    def LoadBinary(self, file):
        self.logger.info(f"Loading program from filepath : {file}")
        with open(file, 'rb') as f:
            program = f.read().hex() 
            print(type(program))
            for i in range(int(len(program)/8)):
                hex_str = program[i*8 + 6:i*8 + 8] + program[i*8 + 4:i*8 + 6] + program[i*8 + 2:i*8 + 4] + program[i*8 : i*8 + 2]
                self.__mem[i*4] = int(hex_str, 16)

