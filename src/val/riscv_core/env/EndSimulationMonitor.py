from common.enum.ahb_enum import HTRANS_TYPE
import os


from pyuvm import uvm_component, uvm_get_port, uvm_tlm_analysis_fifo


class EndSimulationMonitor(uvm_component):
    def __init__(self, name, parent):
        super().__init__(name, parent)
        self.tr_fifo = uvm_tlm_analysis_fifo("tr_fifo", self)
        self.tr_get_port = uvm_get_port("tr_get_port", self)
        self.tr_export = self.tr_fifo.analysis_export
        self.test_running = True
        self.result = 0
        self.test_name = ""

    def connect_phase(self):
        self.tr_get_port.connect(self.tr_fifo.get_export)

    async def run_phase(self):
        self.logger.info("Start run_phase")
        while True:
            tr = await self.tr_get_port.get()
            self.logger.debug(f"Transaction received : {tr}")
            addr_monitored  = 0x90000000
            # if tr.haddr != addr_monitored:
            #     self.logger.debug(f"Address {tr.haddr} is different than {addr_monitored}")
            if tr.haddr == addr_monitored and tr.htrans == HTRANS_TYPE.NONSEQUENTIAL and tr.hwrite:
                self.result = tr.hwdata
                self.test_running = False
                self.logger.debug(f"End of the test detected.")
    
    def report_phase(self):
        super().report_phase()
        if self.result == 1:
            os.environ["TEST_RESULT"] = "PASS"
        elif self.result == 2:
            os.environ["TEST_RESULT"] = "TIMEOUT"
            assert False, "Test timed out"
        else:
            os.environ["TEST_RESULT"] = "FAIL"
            assert False, f"Test failed : {self.result}"
        self.logger.info(f"Test {self.test_name} finished with result: {os.environ['TEST_RESULT']}")
