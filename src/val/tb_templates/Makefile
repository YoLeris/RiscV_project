TOPLEVEL_LANG ?= verilog
SIM ?= verilator
EXTRA_ARGS += --trace-fst --trace-structs --timing
VERILOG_SOURCES ?= ../../rtl/* 

TOPLEVEL=TOP_MODULE
MODULE?=testbench

include $(shell cocotb-config --makefiles)/Makefile.sim

