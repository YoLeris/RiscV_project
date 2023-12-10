TOPLEVEL_LANG ?= verilog
SIM ?= verilator
EXTRA_ARGS += --trace-fst --trace-structs --timing
VERILOG_SOURCES ?= ../../rtl/*
VERILOG_SOURCES += top_dut.sv 

TOPLEVEL=TOP_MODULE
MODULE?=testbench

include $(shell cocotb-config --makefiles)/Makefile.sim

