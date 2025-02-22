class Reg:
    def __init__(self, index, value) -> None:
        self.__index = 0
        self.__val = 0
        self.index = index
        self.val = value

    def __eq__(self, other) -> bool:
        return (self.index == other.index) and (self.val == other.val)

    @property
    def index(self):
        return self.__index

    @index.setter
    def index(self, i):
        if i < 32 and i >= 0:
            self.__index = i
        else:
            self.__index = 0

    @property
    def val(self):
        return self.__val

    @val.setter
    def val(self, i :int):
        if i < 2**32 and i >= 0:
            self.__val = i
        else:
            self.__val = i & (2**32 - 1)
    
    def __str__(self) -> str:
        return f"x{self.index} = 0x{self.val:08X}"