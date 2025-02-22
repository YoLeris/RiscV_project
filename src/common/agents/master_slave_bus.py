from cocotb.queue import QueueEmpty, Queue


class MasterInterface:
    def __init__(self,bus) -> None:
        self.bus = bus
    
    async def get(self):
        tr = await self.bus.master_get()
        return tr
    
    async def put(self, data):
        await self.bus.master_put(data)

class SlaveInterface:
    def __init__(self,bus) -> None:
        self.bus = bus
    
    async def get(self):
        return await self.bus.slave_get()
    
    async def put(self, data):
        await self.bus.slave_put(data)


class MasterSlaveBus:

    def __init__(self) -> None:
        self.master :MasterInterface = MasterInterface(self)
        self.slave :SlaveInterface = SlaveInterface(self)
        self.masterQueue :Queue = Queue()
        self.slaveQueue :Queue = Queue()
    
    async def master_get(self):
        return await self.slaveQueue.get()
    
    async def master_put(self, data):
        await self.masterQueue.put(data)
    
    async def slave_get(self):
        return await self.masterQueue.get()
    
    async def slave_put(self, data):
        await self.slaveQueue.put(data)
