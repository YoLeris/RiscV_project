TOPLEVEL_LANG ?= verilog
SIM ?= verilator


PWD=$(shell pwd)
EXTRA_ARGS += --trace-fst --trace-structs


export VERILOG_SOURCES = $(PWD)/src/rtl/*
# $(ECHO) ${VERILOG_SOURCES}

level0: test_level0.py
	TOPLEVEL := ALU
	MODULE := test_level0

	include $(shell cocotb-config --makefiles)/Makefile.sim

add:
	# TOPLEVEL := ALU
	# MODULE := test_add

	$(MAKE) -C src/val/tests VERILOG_SOURCES=$(VERILOG_SOURCES) #sim

clean:
	rm -rf sim_build
	rm -rf src/val/tests/sim_build
