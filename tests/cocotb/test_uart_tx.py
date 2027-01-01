import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, FallingEdge

import numpy as np

import os

CLK_FREQ = int(os.environ["CLK_FREQ"])
BAUD_RATE = int(os.environ["BAUD_RATE"])
CLKS_PER_BIT = CLK_FREQ // BAUD_RATE
CLK_PERIOD_PS = 2 * round(1e12 / (2 * CLK_FREQ))

# helper functions
async def reset_dut(dut):
    dut.enable.value = 0
    dut.reset.value = 1
    await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.reset.value = 0

async def check_tx(dut, data, retention=0, enable_while_busy=0):
    dut.enable.value = 1
    dut.data.value = int(data)
    await FallingEdge(dut.clk)
    dut.enable.value = 0

    if retention:
        dut.data.value = data ^ 0xFF

    assert (dut.busy.value == 1), "Incorrect busy!"

    for _ in range(CLKS_PER_BIT):
        assert (dut.tx.value == 0), "Start bit incorrect!"
        assert (dut.busy.value == 1), "Incorrect busy!"
        await FallingEdge(dut.clk)

    for b in range(8):
        for cycle in range(CLKS_PER_BIT):
            if enable_while_busy and b == 4:
                if cycle == CLKS_PER_BIT//2:
                    dut.enable.value = 1
                    dut.data.value = data ^ 0xFF
                else:
                    dut.enable.value = 0

            expected = data >> b & 1
            assert (dut.tx.value == expected), f"Expected: {expected}, received: {dut.tx.value}"
            assert (dut.busy.value == 1), "Incorrect busy!"
            await FallingEdge(dut.clk)

    for _ in range(CLKS_PER_BIT):
        assert (dut.tx.value == 1), "Stop bit incorrect!"
        assert (dut.busy.value == 1), "Incorrect busy!"
        await FallingEdge(dut.clk)

    assert (dut.tx.value == 1), "IDLE incorrect!"
    assert (dut.busy.value == 0), "Incorrect busy!"
    
# tests
@cocotb.test()
async def test_reset(dut):
    cocotb.start_soon(
        Clock(dut.clk, CLK_PERIOD_PS, unit="ps").start()
    )
    await reset_dut(dut)

    assert (dut.tx.value == 1), "Incorrect tx!"
    assert (dut.busy.value == 0), "Incorrect busy!"

    dut._log.info("Reset test passed!")

@cocotb.test()
async def test_random_tx(dut):
    cocotb.start_soon(
        Clock(dut.clk, CLK_PERIOD_PS, unit="ps").start()
    )
    await reset_dut(dut)

    rng = np.random.default_rng(123)

    for _ in range(100):
        data = int(rng.integers(0, 256))
        await check_tx(dut, data)
    
    dut._log.info("Random transmission test passed!")

@cocotb.test()
async def test_data_retention(dut):
    cocotb.start_soon(
        Clock(dut.clk, CLK_PERIOD_PS, unit="ps").start()
    )
    await reset_dut(dut)
    await check_tx(dut, 0x25, retention=1)
    
    dut._log.info("Data retention test passed!")

@cocotb.test()
async def test_enable_while_busy(dut):
    cocotb.start_soon(
        Clock(dut.clk, CLK_PERIOD_PS, unit="ps").start()
    )
    await reset_dut(dut)
    await check_tx(dut, 0x25, enable_while_busy=1)
    
    dut._log.info("Enable while busy test passed!")

@cocotb.test()
async def test_reset_mid_tx(dut):
    cocotb.start_soon(
        Clock(dut.clk, CLK_PERIOD_PS, unit="ps").start()
    )
    await reset_dut(dut)

    dut.data.value = 0x00
    dut.enable.value = 1
    await FallingEdge(dut.clk)
    dut.enable.value = 0

    for _ in range(CLKS_PER_BIT * 5):
        await FallingEdge(dut.clk)

    assert dut.busy.value == 1, "Invalid busy!"
    assert dut.tx.value == 0, "Invalid tx!"
    
    await reset_dut(dut)

    assert dut.busy.value == 0, "Busy failed to reset!"
    assert dut.tx.value == 1, "TX failed to reset!"

    await check_tx(dut, 0x43)
    
    dut._log.info("Test reset mid transmission test passed!")