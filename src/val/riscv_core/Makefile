TOPLEVEL_LANG ?= verilog
SIM ?= verilator
EXTRA_ARGS += --trace-fst --trace-structs --timing
VERILOG_SOURCES ?= ../../rtl/common/riscv_definition.sv ../../rtl/*.sv
# VERILOG_SOURCES += top_dut.sv 

VERILATOR_TRACE=1
TOPLEVEL=riscv_core_wrapper
MODULE?=testbench

include $(shell cocotb-config --makefiles)/Makefile.sim

