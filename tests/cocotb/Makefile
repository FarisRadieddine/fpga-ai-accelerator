SIM = verilator
TOPLEVEL_LANG = verilog

VERILOG_SOURCES = $(wildcard $(abspath ../../rtl)/*.sv)

COCOTB_TOPLEVEL ?= systolic_array
COCOTB_TEST_MODULES ?= test_$(COCOTB_TOPLEVEL)

N ?= 2
COMPILE_ARGS += -GN=$(N)

SIM_BUILD = sim_build/$(COCOTB_TOPLEVEL)_$(N)

include $(shell cocotb-config --makefiles)/Makefile.sim
export N