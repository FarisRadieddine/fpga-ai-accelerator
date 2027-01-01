SIM = verilator
TOPLEVEL_LANG = verilog

VERILOG_SOURCES = $(wildcard $(abspath ../../rtl)/*.sv)

COCOTB_TOPLEVEL ?= systolic_array
COCOTB_TEST_MODULES ?= test_$(COCOTB_TOPLEVEL)

N ?= 2
DATA_WIDTH ?= 8
DEPTH ?= 16
CLK_FREQ ?= 27000000
BAUD_RATE ?= 115200

ifeq ($(COCOTB_TOPLEVEL),fifo)
    COMPILE_ARGS += -GDATA_WIDTH=$(DATA_WIDTH)
    COMPILE_ARGS += -GDEPTH=$(DEPTH)
    SIM_BUILD = sim_build/$(COCOTB_TOPLEVEL)_$(DATA_WIDTH)_$(DEPTH)
else ifeq ($(COCOTB_TOPLEVEL),uart_tx)
    COMPILE_ARGS += -GCLK_FREQ=$(CLK_FREQ)
    COMPILE_ARGS += -GBAUD_RATE=$(BAUD_RATE)
    SIM_BUILD = sim_build/$(COCOTB_TOPLEVEL)_$(CLK_FREQ)_$(BAUD_RATE)
else
    COMPILE_ARGS += -GN=$(N)
    SIM_BUILD = sim_build/$(COCOTB_TOPLEVEL)_$(N)
endif

export N
export DATA_WIDTH
export DEPTH
export CLK_FREQ
export BAUD_RATE

include $(shell cocotb-config --makefiles)/Makefile.sim