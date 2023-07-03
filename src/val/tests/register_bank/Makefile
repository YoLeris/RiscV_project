TOPLEVEL_LANG ?= verilog
SIM ?= verilator
EXTRA_ARGS += --trace-fst --trace-structs

TOPLEVEL=RiscV_integer_registers_state
MODULE?=test_reset

include $(shell cocotb-config --makefiles)/Makefile.sim

