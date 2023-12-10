TOPLEVEL_LANG ?= verilog
SIM ?= verilator


PWD=$(shell pwd)
EXTRA_ARGS += --trace-fst --trace-structs
TEST?=

# export VERILOG_SOURCES = $(PWD)/src/rtl/*

ifeq ($(TEST), )
	MODULE_ARG = 
else
	MODULE_ARG = "MODULE=$(TEST)"
endif
$(info MODULE_ARG value $(MODULE_ARG))


alu: $(VERILOG_SOURCES)
	$(MAKE) -C src/val/alu 

bank_register: $(VERILOG_SOURCES)
	$(MAKE) -C src/val/bank_register
	
reg_bank: $(VERILOG_SOURCES)
	$(MAKE) -C src/val/tests/register_bank

make clk:
	$(MAKE) -C src/val/counter_and_clk_experiments

clean:
	rm -rf sim_build
	rm -rf */*/*/sim_build
	rm -f  */*/*/dump.fst
	# rm -rf src/val/bank_register/sim_build
	# rm -f  src/val/bank_register/dump.fst
