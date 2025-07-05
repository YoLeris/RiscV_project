from pyuvm import *
# from tests.base_test import BaseTest
from tests.instr_testing_test import LastInstructionTest, AllInstructionTest
from tests.program_test import ProgramTest
import os
import glob

# @cocotb.test()
# async def test_last_instr(dut):
#     await uvm_root().run_test(LastInstructionTest)

@cocotb.test()
async def test_all_instr(dut):
    await uvm_root().run_test(AllInstructionTest)

# @cocotb.test()
# async def test_program(dut):
#     test_dir = "riscv_software_tests/output/rv32ui"
#     print(os.path.join(os.getcwd(), test_dir))
#     print(glob.glob(os.path.join(os.getcwd(), test_dir, "*.bin")))
#     testlist = [os.path.splitext(os.path.basename(f))[0] for f in glob.glob(os.path.join(os.getcwd(), test_dir, "*.bin"))]
#     # testlist = ['rv32ui-p-simple','rv32ui-p-addi',
#     #             'rv32ui-p-add', 'rv32ui-p-and', 'rv32ui-p-andi',
#     #             'rv32ui-p-auipc', 'rv32ui-p-beq', 'rv32ui-p-bge',
#     #             'rv32ui-p-bgeu', 'rv32ui-p-blt', 'rv32ui-p-bltu',
#     #             'rv32ui-p-bne', 'rv32ui-p-lb', 'rv32ui-p-lbu',
#     #             'rv32ui-p-lh', 'rv32ui-p-lhu', 'rv32ui-p-lw',
#     #             'rv32ui-p-or', 'rv32ui-p-ori',
#     #             'rv32ui-p-sb', 'rv32ui-p-sh', 'rv32ui-p-sll',
#     #             'rv32ui-p-slli', 'rv32ui-p-slt', 'rv32ui-p-slti',
#     #             'rv32ui-p-sltiu', 'rv32ui-p-sltu', 'rv32ui-p-sra',
#     #             'rv32ui-p-srai', 'rv32ui-p-srl', 'rv32ui-p-srli',
#     #             'rv32ui-p-sub', 'rv32ui-p-xor', 'rv32ui-p-xori']
#     print(testlist)
#     test_result = {}
#     for t in testlist:

#         os.environ["TESTNAME"] = f"{test_dir}/{t}"
#         os.environ["TEST_RESULT"] = "RUNNING"
#         await uvm_root().run_test(ProgramTest)
#         result = os.environ["TEST_RESULT"]
#         test_result[t] = result
#     print("All tests finished.")
#     test_failing = 0
#     for test, result in test_result.items():
#         print(f"Test {test} result: {result}")
#         if result == "FAIL" or result == "TIMEOUT":
#             test_failing += 1
#     if test_failing > 0:
#         print(f"Some tests failed: {test_failing} out of {len(test_result)}")
#         raise Exception(f"Some tests failed: {test_failing} out of {len(test_result)}")
    