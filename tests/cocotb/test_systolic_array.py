import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, FallingEdge

import numpy as np

# helper functions
async def reset_dut(dut):
    dut.enable.value = 0
    dut.reset.value = 1
    await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.reset.value = 0

async def check_systolic_array(dut, A, B, reset, enable, pause_midway = 0):
    dut.enable.value = enable
    dut.reset.value = reset

    N = len(dut.a_in)
    initial_output = np.array([[dut.c_out[i][j].value.to_signed() for j in range(N)] for i in range(N)], dtype=np.int32)

    for i in range(3 * N - 2):
        if pause_midway and i == max(1, N//2):
            c_out_cpy = np.array([[dut.c_out[i][j].value.to_signed() for j in range(N)] for i in range(N)], dtype=np.int32)
            dut.enable.value = 0

            for k in range(5):
                await FallingEdge(dut.clk)

            c_out_curr = np.array([[dut.c_out[i][j].value.to_signed() for j in range(N)] for i in range(N)], dtype=np.int32)

            assert np.array_equal(c_out_curr, c_out_cpy), f"Expected {c_out_cpy}, received {c_out_curr}"
            dut.enable.value = 1

        dut.a_in.value = [int(A[n][i-n]) if 0 <= i-n < N else 0 for n in range(N)]
        dut.b_in.value = [int(B[i-n][n]) if 0 <= i-n < N else 0 for n in range(N)]

        await FallingEdge(dut.clk)
    
    actual = np.array([[dut.c_out[i][j].value.to_signed() for j in range(N)] for i in range(N)], dtype=np.int32)

    if (reset == 1):
        expected = np.zeros((N, N), dtype=np.int32)
    elif (enable == 0):
        expected = initial_output
    else:
        expected = np.matmul(A.astype(np.int32), B.astype(np.int32))

    assert np.array_equal(actual, expected), f"Expected {expected}, received {actual}"

    dut.enable.value = 0
    dut.reset.value = 0

# tests
@cocotb.test()
async def test_reset(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    await reset_dut(dut)

    N = len(dut.a_in)

    A = np.ones((N,N), dtype=np.int8)
    B = np.ones((N,N), dtype=np.int8)

    await check_systolic_array(dut, A, B, 0, 1)
    await check_systolic_array(dut, A, B, 1, 1)

    dut._log.info("Reset test passed!")

@cocotb.test()
async def test_random(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    N = len(dut.a_in)
    rng = np.random.default_rng(123)

    for i in range(100):
        await reset_dut(dut)
        A = rng.integers(low=-128, high=128, size=(N, N), dtype=np.int8)
        B = rng.integers(low=-128, high=128, size=(N, N), dtype=np.int8)
        await check_systolic_array(dut, A, B, 0, 1)

    dut._log.info("Random test passed!")

@cocotb.test()
async def test_disable(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    N = len(dut.a_in)
    rng = np.random.default_rng(123)

    await reset_dut(dut)
    A = rng.integers(low=-128, high=128, size=(N, N), dtype=np.int8)
    B = rng.integers(low=-128, high=128, size=(N, N), dtype=np.int8)
    await check_systolic_array(dut, A, B, 0, 1, pause_midway=1)

    dut._log.info("Disable test passed!")

@cocotb.test()
async def test_extreme_values(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    N = len(dut.a_in)

    await reset_dut(dut)
    A = np.full((N, N), -128, dtype=np.int8)
    B = np.full((N, N), -128, dtype=np.int8)
    await check_systolic_array(dut, A, B, 0, 1)
    
    await reset_dut(dut)
    A = np.full((N, N), 127, dtype=np.int8)
    B = np.full((N, N), 127, dtype=np.int8)
    await check_systolic_array(dut, A, B, 0, 1)

    await reset_dut(dut)
    A = np.full((N, N), -128, dtype=np.int8)
    B = np.full((N, N), 127, dtype=np.int8)
    await check_systolic_array(dut, A, B, 0, 1)

    dut._log.info("Extreme Values test passed!")