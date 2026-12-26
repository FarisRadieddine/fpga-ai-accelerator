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

async def check_matrix_loader(dut, A, B, reset=0, pause_midway = 0):
    
    dut.enable.value = 1
    dut.reset.value = reset
    dut.start.value = 1

    dut.A.value = A.tolist()
    dut.B.value = B.tolist()

    N = len(dut.A)

    for i in range(3 * N - 2):
        if pause_midway and i == max(1, N//2):
            a_out_cpy = np.array([dut.a_out[n].value.to_signed() for n in range(N)], dtype=np.int8)
            b_out_cpy = np.array([dut.b_out[n].value.to_signed() for n in range(N)], dtype=np.int8)
            dut.enable.value = 0

            for k in range(5):
                await FallingEdge(dut.clk)

            a_out_curr = np.array([dut.a_out[n].value.to_signed() for n in range(N)], dtype=np.int8)
            b_out_curr = np.array([dut.b_out[n].value.to_signed() for n in range(N)], dtype=np.int8)

            assert np.array_equal(a_out_cpy, a_out_curr), f"Expected a_out = {a_out_cpy}, received a_out = {a_out_curr}"
            assert np.array_equal(b_out_cpy, b_out_curr), f"Expected b_out = {b_out_cpy}, received b_out = {b_out_curr}"
            dut.enable.value = 1

        if (reset):
            exp_a_out = np.zeros(N, dtype=np.int8)
            exp_b_out = np.zeros(N, dtype=np.int8)
        else:
            exp_a_out = np.array([int(A[n][i-n]) if 0 <= i-n < N else 0 for n in range(N)], dtype=np.int8)
            exp_b_out = np.array([int(B[i-n][n]) if 0 <= i-n < N else 0 for n in range(N)], dtype=np.int8)

        await FallingEdge(dut.clk)
        dut.start.value = 0

        actual_a_out = np.array([dut.a_out[n].value.to_signed() for n in range(N)], dtype=np.int8)
        actual_b_out = np.array([dut.b_out[n].value.to_signed() for n in range(N)], dtype=np.int8)

        assert np.array_equal(exp_a_out, actual_a_out), f"Expected a_out = {exp_a_out}, received a_out = {actual_a_out}"
        assert np.array_equal(exp_b_out, actual_b_out), f"Expected b_out = {exp_b_out}, received b_out = {actual_b_out}"
        assert dut.done.value == 0, f"Premature done at cycle {i}!"
        assert dut.busy.value == (0 if reset else 1), f"Incorrect busy at cycle {i}!"

    if not reset:
        await FallingEdge(dut.clk)
        assert dut.done.value == 1, "Done failed!"
        assert dut.busy.value == 0, "Busy failed!"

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

    await check_matrix_loader(dut, A, B, reset=1)
    
    dut._log.info("Reset test passed!")

@cocotb.test()
async def test_random(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    N = len(dut.A)
    rng = np.random.default_rng(123)

    await reset_dut(dut)

    for i in range(100):
        A = rng.integers(low=-128, high=128, size=(N, N), dtype=np.int8)
        B = rng.integers(low=-128, high=128, size=(N, N), dtype=np.int8)
        await check_matrix_loader(dut, A, B)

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
    await check_matrix_loader(dut, A, B, pause_midway=1)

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
    await check_matrix_loader(dut, A, B)
    
    await reset_dut(dut)
    A = np.full((N, N), 127, dtype=np.int8)
    B = np.full((N, N), 127, dtype=np.int8)
    await check_matrix_loader(dut, A, B)

    await reset_dut(dut)
    A = np.full((N, N), -128, dtype=np.int8)
    B = np.full((N, N), 127, dtype=np.int8)
    await check_matrix_loader(dut, A, B)

    dut._log.info("Extreme Values test passed!")