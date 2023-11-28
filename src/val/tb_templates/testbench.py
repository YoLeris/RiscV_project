from pyuvm import *
from tests.base_test import BaseTest

async def test_alu():
    await uvm_root().run_test(BaseTest)