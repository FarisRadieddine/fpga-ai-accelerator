SIM = verilator
TOPLEVEL_LANG = verilog

VERILOG_SOURCES = $(wildcard $(abspath ../../rtl)/*.sv)

COCOTB_TOPLEVEL ?= systolic_array
COCOTB_TEST_MODULES ?= test_$(COCOTB_TOPLEVEL)

N ?= 2
DATA_WIDTH ?= 8
DEPTH ?= 16

ifeq ($(COCOTB_TOPLEVEL),fifo)
    COMPILE_ARGS += -GDATA_WIDTH=$(DATA_WIDTH)
    COMPILE_ARGS += -GDEPTH=$(DEPTH)
    SIM_BUILD = sim_build/$(COCOTB_TOPLEVEL)_$(DATA_WIDTH)_$(DEPTH)
else
    COMPILE_ARGS += -GN=$(N)
    SIM_BUILD = sim_build/$(COCOTB_TOPLEVEL)_$(N)
endif

export N
export DATA_WIDTH
export DEPTH

include $(shell cocotb-config --makefiles)/Makefile.sim