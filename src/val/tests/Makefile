TOPLEVEL_LANG ?= verilog
SIM ?= verilator
EXTRA_ARGS += --trace-fst --trace-structs


PWD=$(shell pwd)

# VERILOG_SOURCES = $(PWD)/src/rtl/*

TOPLEVEL := ALU
# MODULE ?= test_add test_or


# clean:
# 	rm -rf sim_build

# @echo "VERILOG_SOURCES=$(VERILOG_SOURCES)"

# sim:
include $(shell cocotb-config --makefiles)/Makefile.sim

