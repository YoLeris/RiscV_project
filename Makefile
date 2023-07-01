TOPLEVEL_LANG ?= verilog
SIM ?= verilator


PWD=$(shell pwd)
EXTRA_ARGS += --trace-fst --trace-structs
MODULE=test_or,test_add,test_and,test_sub,test_xor

export VERILOG_SOURCES = $(PWD)/src/rtl/*
# $(ECHO) ${VERILOG_SOURCES}

*: *.py
	$(MAKE) -C src/val/tests VERILOG_SOURCES=$(VERILOG_SOURCES) MODULE=$^

level0: test_level0.py
	TOPLEVEL := ALU
	MODULE := test_level0

	include $(shell cocotb-config --makefiles)/Makefile.sim

add:
	# TOPLEVEL := ALU
	# MODULE := test_add

	$(MAKE) -C src/val/tests VERILOG_SOURCES=$(VERILOG_SOURCES) MODULE=test_add

alu: $(VERILOG_SOURCES)
	$(MAKE) -C src/val/tests VERILOG_SOURCES=$(VERILOG_SOURCES) MODULE=$(MODULE)

clean:
	rm -rf sim_build
	rm -rf src/val/tests/sim_build
	rm src/val/tests/dump.fst
