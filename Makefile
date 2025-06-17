TOPLEVEL_LANG ?= verilog
SIM ?= verilator


PWD=$(shell pwd)
EXTRA_ARGS += --trace-fst --trace-structs
TEST?=
MODULE = alu bank_register riscv_core lsu
# export VERILOG_SOURCES = $(PWD)/src/rtl/*

ifeq ($(TEST), )
	MODULE_ARG = 
else
	MODULE_ARG = "MODULE=$(TEST)"
endif
$(info MODULE_ARG value $(MODULE_ARG))

$(MODULE): $(VERILOG_SOURCES)
	$(MAKE) -C src/val/$@

# alu: $(VERILOG_SOURCES)
# 	$(MAKE) -C src/val/alu 

# bank_register: $(VERILOG_SOURCES)
# 	$(MAKE) -C src/val/bank_register
	
# reg_bank: $(VERILOG_SOURCES)
# 	$(MAKE) -C src/val/tests/register_bank

# Generate the riscv-tests binary
PARENT_DIR := $(dir $(abspath $(lastword $(MAKEFILE_LIST))))
PARENT_DIR := $(patsubst %/,%,$(PARENT_DIR))
rv_tests_src_dir := $(PARENT_DIR)/riscv_software_tests
rv_tests:
	$(MAKE) -C riscv_software_tests -f $(rv_tests_src_dir)/Makefile src_dir=$(rv_tests_src_dir) XLEN=32

clk:
	$(MAKE) -C src/val/counter_and_clk_experiments

clean:
	rm -rf sim_build
	rm -rf */*/*/sim_build
	rm -f  */*/*/dump.fst
	rm -rf src/val/riscv_core/sim_run
	[ ! -d riscv_software_tests ] || $(MAKE) -C riscv_software_tests -f $(rv_tests_src_dir)/Makefile src_dir=$(rv_tests_src_dir) XLEN=32 clean
