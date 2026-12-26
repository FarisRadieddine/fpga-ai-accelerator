import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, FallingEdge

import numpy as np

# helper functions
async def reset_dut(dut):
    dut.enable.value = 0
    dut.reset.value = 1
    dut.start.value = 0
    await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.reset.value = 0

async def check_matmul_core(dut, A, B, reset=0, pause_midway = 0):
    
    dut.enable.value = 1
    dut.reset.value = reset
    dut.start.value = 1

    dut.A.value = A.tolist()
    dut.B.value = B.tolist()

    N = len(dut.A)

    await FallingEdge(dut.clk)
    dut.start.value = 0

    for i in range(3 * N - 2):
        if pause_midway and i == max(1, N//2):
            C_cpy = np.array([[dut.C[i][j].value.to_signed() for j in range(N)] for i in range(N)], dtype=np.int32)
            dut.enable.value = 0

            for k in range(5):
                await FallingEdge(dut.clk)

            C_curr = np.array([[dut.C[i][j].value.to_signed() for j in range(N)] for i in range(N)], dtype=np.int32)

            assert np.array_equal(C_curr, C_cpy), f"Expected {C_cpy}, received {C_curr}"
            dut.enable.value = 1

        assert dut.done.value == 0, f"Premature done at cycle {i}"
        assert dut.busy.value == (0 if reset else 1), f"Incorrect busy at cycle {i}"
        await FallingEdge(dut.clk)

    assert dut.done.value == (0 if reset else 1), "Done failed!"
    assert dut.busy.value == 0, "Busy failed!"

    actual = np.array([[dut.C[i][j].value.to_signed() for j in range(N)] for i in range(N)], dtype=np.int32)
    if (reset):
        expected = np.zeros((N, N), dtype=np.int32)
    else:
        expected = np.matmul(A.astype(np.int32), B.astype(np.int32))

    assert np.array_equal(actual, expected), f"Expected {expected}, received {actual}"

    await FallingEdge(dut.clk)
    assert dut.done.value == 0, "Done did not reset!"

# tests
@cocotb.test()
async def test_reset(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    await reset_dut(dut)

    N = len(dut.A)

    A = np.ones((N,N), dtype=np.int8)
    B = np.ones((N,N), dtype=np.int8)

    await check_matmul_core(dut, A, B, reset=1)
    
    dut._log.info("Reset test passed!")

@cocotb.test()
async def test_random(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    N = len(dut.A)
    rng = np.random.default_rng(123)

    for i in range(100):
        await reset_dut(dut)
        A = rng.integers(low=-128, high=128, size=(N, N), dtype=np.int8)
        B = rng.integers(low=-128, high=128, size=(N, N), dtype=np.int8)
        await check_matmul_core(dut, A, B)

    dut._log.info("Random test passed!")

@cocotb.test()
async def test_disable(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    N = len(dut.A)
    rng = np.random.default_rng(123)

    await reset_dut(dut)
    A = rng.integers(low=-128, high=128, size=(N, N), dtype=np.int8)
    B = rng.integers(low=-128, high=128, size=(N, N), dtype=np.int8)
    await check_matmul_core(dut, A, B, pause_midway=1)

    dut._log.info("Disable test passed!")

@cocotb.test()
async def test_extreme_values(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    N = len(dut.A)

    await reset_dut(dut)
    A = np.full((N, N), -128, dtype=np.int8)
    B = np.full((N, N), -128, dtype=np.int8)
    await check_matmul_core(dut, A, B)
    
    await reset_dut(dut)
    A = np.full((N, N), 127, dtype=np.int8)
    B = np.full((N, N), 127, dtype=np.int8)
    await check_matmul_core(dut, A, B)

    await reset_dut(dut)
    A = np.full((N, N), -128, dtype=np.int8)
    B = np.full((N, N), 127, dtype=np.int8)
    await check_matmul_core(dut, A, B)

    dut._log.info("Extreme Values test passed!")