SIM = verilator
TOPLEVEL_LANG = verilog

VERILOG_SOURCES = $(abspath ../../rtl/mac.sv)
VERILOG_SOURCES += $(abspath ../../rtl/pe.sv)
VERILOG_SOURCES += $(abspath ../../rtl/systolic_array.sv)

COCOTB_TOPLEVEL = systolic_array
COCOTB_TEST_MODULES = test_systolic_array

N ?= 2
COMPILE_ARGS += -GN=$(N)

include $(shell cocotb-config --makefiles)/Makefile.sim