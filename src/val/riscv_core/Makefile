TOPLEVEL_LANG ?= verilog
SIM ?= verilator
EXTRA_ARGS += --trace-fst --trace-structs --timing
VERILOG_SOURCES ?= ../../rtl/*
# VERILOG_SOURCES += top_dut.sv 

VERILATOR_TRACE=1
TOPLEVEL=riscv_core_wrapper
MODULE?=testbench

include $(shell cocotb-config --makefiles)/Makefile.sim

