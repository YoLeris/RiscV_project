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

clk:
	$(MAKE) -C src/val/counter_and_clk_experiments

clean:
	rm -rf sim_build
	rm -rf */*/*/sim_build
	rm -f  */*/*/dump.fst
