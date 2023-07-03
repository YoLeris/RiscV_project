TOPLEVEL_LANG ?= verilog
SIM ?= verilator


PWD=$(shell pwd)
EXTRA_ARGS += --trace-fst --trace-structs
TEST?=

export VERILOG_SOURCES = $(PWD)/src/rtl/*

ifeq ($(TEST), )
	MODULE_ARG = 
else
	MODULE_ARG = "MODULE=$(TEST)"
endif
$(info MODULE_ARG value $(MODULE_ARG))


alu: $(VERILOG_SOURCES)
	$(MAKE) -C src/val/tests/alu VERILOG_SOURCES=$(VERILOG_SOURCES) $(MODULE_ARG)
	
reg_bank: $(VERILOG_SOURCES)
	$(MAKE) -C src/val/tests/register_bank VERILOG_SOURCES=$(VERILOG_SOURCES) $(MODULE_ARG)

clean:
	rm -rf sim_build
	rm -rf src/val/tests/alu/sim_build
	rm src/val/tests/alu/dump.fst
	rm -rf src/val/tests/register_bank/sim_build
	rm src/val/tests/register_bank/dump.fst
