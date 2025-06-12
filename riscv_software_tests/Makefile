
XLEN ?= 32

src_dir := .
isa_src_dir := $(src_dir)/riscv-tests/isa

ifeq ($(XLEN),64)
include $(isa_src_dir)/rv64ui/Makefrag
include $(isa_src_dir)/rv64uc/Makefrag
include $(isa_src_dir)/rv64um/Makefrag
include $(isa_src_dir)/rv64ua/Makefrag
include $(isa_src_dir)/rv64uf/Makefrag
include $(isa_src_dir)/rv64ud/Makefrag
include $(isa_src_dir)/rv64uzfh/Makefrag
include $(isa_src_dir)/rv64uzba/Makefrag
include $(isa_src_dir)/rv64uzbb/Makefrag
include $(isa_src_dir)/rv64uzbc/Makefrag
include $(isa_src_dir)/rv64uzbs/Makefrag
include $(isa_src_dir)/rv64si/Makefrag
include $(isa_src_dir)/rv64ssvnapot/Makefrag
include $(isa_src_dir)/rv64mi/Makefrag
include $(isa_src_dir)/rv64mzicbo/Makefrag
include $(isa_src_dir)/hypervisor/Makefrag
endif
include $(isa_src_dir)/rv32ui/Makefrag
# include $(isa_src_dir)/rv32uc/Makefrag
# include $(isa_src_dir)/rv32um/Makefrag
# include $(isa_src_dir)/rv32ua/Makefrag
# include $(isa_src_dir)/rv32uf/Makefrag
# include $(isa_src_dir)/rv32ud/Makefrag
# include $(isa_src_dir)/rv32uzfh/Makefrag
# include $(isa_src_dir)/rv32uzba/Makefrag
# include $(isa_src_dir)/rv32uzbb/Makefrag
# include $(isa_src_dir)/rv32uzbc/Makefrag
# include $(isa_src_dir)/rv32uzbs/Makefrag
# include $(isa_src_dir)/rv32si/Makefrag
# include $(isa_src_dir)/rv32mi/Makefrag

default: all

#--------------------------------------------------------------------
# Build rules
#--------------------------------------------------------------------

RISCV_PREFIX ?= riscv$(XLEN)-unknown-elf-
RISCV_GCC ?= $(RISCV_PREFIX)gcc
RISCV_GCC_OPTS ?= -static -mcmodel=medany -fvisibility=hidden -nostdlib -nostartfiles
RISCV_OBJDUMP ?= $(RISCV_PREFIX)objdump --disassemble-all --disassemble-zeroes --section=.text --section=.text.startup --section=.text.init --section=.data
RISCV_SIM ?= spike
RISCV_OBJCOPY ?= $(RISCV_PREFIX)objcopy -O binary

# To indicate Make to look for source files in the riscv-tests/isa directory
vpath %.S $(isa_src_dir)

#------------------------------------------------------------
# Build assembly tests

%.bin: %
	$(RISCV_OBJCOPY) $< $@
%.dump: %
	$(RISCV_OBJDUMP) $< > $@

# Define the compile_template that is executed with $eval( $(call compile_template, name, options) )
define compile_template

$$($(1)_p_tests): $(1)-p-%: $(1)/%.S
	$$(RISCV_GCC) $(2) $$(RISCV_GCC_OPTS) -I$(src_dir)/local_env/p -I$(isa_src_dir)/macros/scalar -T$(isa_src_dir)/../env/p/link.ld $$< -o $$@
$(1)_tests += $$($(1)_p_tests)

# $$($(1)_v_tests): $(1)-v-%: $(1)/%.S
# 	$$(RISCV_GCC) $(2) $$(RISCV_GCC_OPTS) -DENTROPY=0x$$(shell echo \$$@ | md5sum | cut -c 1-7) -std=gnu99 -O2 -I$(src_dir)/local_env/v -I$(isa_src_dir)/macros/scalar -T$(isa_src_dir)/../env/v/link.ld $(isa_src_dir)/../env/v/entry.S $(isa_src_dir)/../env/v/*.c $$< -o $$@
# $(1)_tests += $$($(1)_v_tests)

# output/$(1)/%.dump: %.dump

$(1)_tests_dump = $$(addsuffix .dump, $$($(1)_tests))

$(1): $$($(1)_tests_dump)

.PHONY: $(1)

COMPILER_SUPPORTS_$(1) := $$(shell $$(RISCV_GCC) $(2) -c -x c /dev/null -o /dev/null 2> /dev/null; echo $$$$?)

ifeq ($$(COMPILER_SUPPORTS_$(1)),0)
tests += $$($(1)_tests)
endif

# End of the define block
endef

$(eval $(call compile_template,rv32ui,-march=rv32g -mabi=ilp32))
# $(eval $(call compile_template,rv32uc,-march=rv32g -mabi=ilp32))
# $(eval $(call compile_template,rv32um,-march=rv32g -mabi=ilp32))
# $(eval $(call compile_template,rv32ua,-march=rv32g -mabi=ilp32))
# $(eval $(call compile_template,rv32uf,-march=rv32g -mabi=ilp32))
# $(eval $(call compile_template,rv32ud,-march=rv32g -mabi=ilp32))
# $(eval $(call compile_template,rv32uzfh,-march=rv32g_zfh -mabi=ilp32))
# $(eval $(call compile_template,rv32uzba,-march=rv32g_zba -mabi=ilp32))
# $(eval $(call compile_template,rv32uzbb,-march=rv32g_zbb -mabi=ilp32))
# $(eval $(call compile_template,rv32uzbc,-march=rv32g_zbc -mabi=ilp32))
# $(eval $(call compile_template,rv32uzbs,-march=rv32g_zbs -mabi=ilp32))
# $(eval $(call compile_template,rv32si,-march=rv32g -mabi=ilp32))
# $(eval $(call compile_template,rv32mi,-march=rv32g -mabi=ilp32))
ifeq ($(XLEN),64)
$(eval $(call compile_template,rv64ui,-march=rv64g -mabi=lp64))
$(eval $(call compile_template,rv64uc,-march=rv64g -mabi=lp64))
$(eval $(call compile_template,rv64um,-march=rv64g -mabi=lp64))
$(eval $(call compile_template,rv64ua,-march=rv64g -mabi=lp64))
$(eval $(call compile_template,rv64uf,-march=rv64g -mabi=lp64))
$(eval $(call compile_template,rv64ud,-march=rv64g -mabi=lp64))
$(eval $(call compile_template,rv64uzfh,-march=rv64g_zfh -mabi=lp64))
$(eval $(call compile_template,rv64uzba,-march=rv64g_zba -mabi=lp64))
$(eval $(call compile_template,rv64uzbb,-march=rv64g_zbb -mabi=lp64))
$(eval $(call compile_template,rv64uzbc,-march=rv64g_zbc -mabi=lp64))
$(eval $(call compile_template,rv64uzbs,-march=rv64g_zbs -mabi=lp64))
$(eval $(call compile_template,rv64mzicbo,-march=rv64g_zicboz -mabi=lp64))
$(eval $(call compile_template,rv64si,-march=rv64g -mabi=lp64))
$(eval $(call compile_template,rv64ssvnapot,-march=rv64g -mabi=lp64))
$(eval $(call compile_template,rv64mi,-march=rv64g -mabi=lp64))
$(eval $(call compile_template,hypervisor,-march=rv64gh -mabi=lp64))
endif

$(info $(tests))
tests_dump = $(addsuffix .dump, $(tests))
tests_bin = $(addsuffix .bin, $(tests))
tests_hex = $(addsuffix .hex, $(tests))
tests_out = $(addsuffix .out, $(filter rv64%,$(tests)))
tests32_out = $(addsuffix .out32, $(filter rv32%,$(tests)))
dir = output

define move_bin_template 

output/$(1)/%.bin: %.bin
	@mkdir -p output/$(1)
	mv $$< $$@
	
output/$(1)/%: %
	@mkdir -p output/$(1)
	mv $$< $$@
	
output/$(1)/%.dump: %.dump
	@mkdir -p output/$(1)
	mv $$< $$@

move_bin += $$(addprefix output/$(1)/, $$(tests_bin))
move_dump += $$(addprefix output/$(1)/, $$(tests_dump))
move_elf += $$(addprefix output/$(1)/, $$(tests))
dir += output/$(1)
$($info $(move_bin))
endef


$(eval $(call move_bin_template,rv32ui))

run: $(tests_out) $(tests32_out)

junk += $(tests) $(tests_dump) $(tests_hex) $(tests_out) $(tests32_out) $(tests_bin) $(move_bin) $(move_dump) $(move_elf) $(dir)

#------------------------------------------------------------
# Default

all: $(tests_dump) $(tests_bin) $(move_bin) $(move_dump) $(move_elf)

#------------------------------------------------------------
# Clean up

clean:
	rm -rf $(junk)