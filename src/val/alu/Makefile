TOPLEVEL_LANG ?= verilog
SIM ?= verilator
EXTRA_ARGS += --trace-fst --trace-structs --timing
VERILOG_SOURCES ?= ../../rtl/common/riscv_definition.sv ../../rtl/*.sv
VERILOG_SOURCES += top_alu.sv

$(info VERILOG_SOURCES value $(VERILOG_SOURCES))

TOPLEVEL=TOP_ALU
MODULE?=testbench

include $(shell cocotb-config --makefiles)/Makefile.sim

