TOPLEVEL_LANG ?= verilog
SIM ?= verilator
EXTRA_ARGS += --trace-fst --trace-structs --timing
VERILOG_SOURCES ?= ../../rtl/common/riscv_definition.sv ../../rtl/*.sv LSU_wrapper.sv

VERILATOR_TRACE=1
TOPLEVEL=LSU_wrapper
MODULE?=testbench

include $(shell cocotb-config --makefiles)/Makefile.sim

