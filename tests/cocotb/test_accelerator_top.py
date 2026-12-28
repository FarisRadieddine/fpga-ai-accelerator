import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, FallingEdge, Timer

import numpy as np

import os

N = int(os.environ["N"])

# helper functions
async def reset_dut(dut):
    dut.reset.value = 1
    dut.drdy.value = 0
    dut.tx_available.value = 0
    dut.rx.value = 0
    await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.reset.value = 0

async def send_matrices(dut, A, B, rx_stalls=0):
    dut.reset.value = 0
    
    dut.drdy.value = 1
    await FallingEdge(dut.clk)

    for i in range(N):
        for j in range(N):
            dut.rx.value = int(A[i][j])

            if (rx_stalls and i == N//2):
                dut.drdy.value = 0
                await Timer(1, unit="ns")

                for _ in range(10):
                    assert (dut.consume_byte.value == 0), f"Consumed byte during stall!"
                    await FallingEdge(dut.clk)

                dut.drdy.value = 1

            await Timer(1, unit="ns")
            assert (dut.consume_byte.value == 1), f"Consume byte incorrect! Failed at row {i}, col {j}"
            await FallingEdge(dut.clk)

    for i in range(N):
        for j in range(N):
            dut.rx.value = int(B[i][j])
            await Timer(1, unit="ns")
            assert (dut.consume_byte.value == 1), f"Consume byte incorrect! Failed at row {i}, col {j}"
            await FallingEdge(dut.clk)

    dut.drdy.value = 0

async def receive_matrix(dut, tx_backpressure=0):
    dut.reset.value = 0

    result = np.zeros((N, N), dtype=np.int32)
    received_bytes = []

    timeout = 5*N + 10
    count = 0
    while (dut.tx_valid.value == 0):
        await FallingEdge(dut.clk)
        count += 1
        assert (count < timeout), f"Computation timed out!"

    dut.tx_available.value = 1

    for i in range(N):
        for j in range(N):
            for b in range(4):
                if (tx_backpressure and i == N-1 and j == N-1 and b == 3):
                    await Timer(1, unit="ns")

                    expected = dut.tx.value.to_unsigned()
                    dut.tx_available.value = 0
                    await Timer(1, unit="ns")

                    for _ in range(10):
                        assert (dut.tx_valid.value == 1), f"tx_valid reset during TX backpressure!"
                        assert (dut.tx.value.to_unsigned() == expected), f"TX failed to remain unchanged!"
                        await FallingEdge(dut.clk)

                    dut.tx_available.value = 1
                
                await Timer(1, unit="ns")
                received_bytes.append(dut.tx.value.to_unsigned())

                assert (dut.tx_valid.value == 1), f"tx_valid was not toggled at row {i}, col {j}, byte {b}"
                await FallingEdge(dut.clk)
            result[i][j] = int.from_bytes(received_bytes, byteorder='little', signed=True)
            received_bytes = []

    assert (dut.tx_valid.value == 0), f"tx_valid didn't reset!"
    dut.tx_available.value = 0
    return result

async def check_matmul(dut, A, B, C):
    product = np.matmul(A, B, dtype=np.int32)

    assert np.array_equal(product, C), f"Expected: {product}, received: {C}"

# tests
@cocotb.test()
async def test_consecutive_random_matmul(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    rng = np.random.default_rng(123)

    await reset_dut(dut)

    for _ in range(100):
        A = rng.integers(low=-128, high=128, size=(N,N), dtype=np.int8)
        B = rng.integers(low=-128, high=128, size=(N,N), dtype=np.int8)
        await send_matrices(dut, A, B)
        C = await receive_matrix(dut)
        await check_matmul(dut, A, B, C)

    dut._log.info("Consecutive Random Matrix Multiply test passed!")

@cocotb.test()
async def test_extremes(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    await reset_dut(dut)

    A = np.full((N, N), 127, dtype=np.int8)
    B = np.full((N, N), 127, dtype=np.int8)
    await send_matrices(dut, A, B)
    C = await receive_matrix(dut)
    await check_matmul(dut, A, B, C)

    A = np.full((N, N), -128, dtype=np.int8)
    B = np.full((N, N), 127, dtype=np.int8)
    await send_matrices(dut, A, B)
    C = await receive_matrix(dut)
    await check_matmul(dut, A, B, C)

    A = np.full((N, N), -128, dtype=np.int8)
    B = np.full((N, N), -128, dtype=np.int8)
    await send_matrices(dut, A, B)
    C = await receive_matrix(dut)
    await check_matmul(dut, A, B, C)

    A = np.ones((N, N), dtype=np.int8)
    B = np.ones((N, N), dtype=np.int8)
    await send_matrices(dut, A, B)
    C = await receive_matrix(dut)
    await check_matmul(dut, A, B, C)

    dut._log.info("Extremes test passed!")

@cocotb.test()
async def test_zero_and_identity(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    rng = np.random.default_rng(123)

    await reset_dut(dut)

    A = np.identity(N, dtype=np.int8)
    B = rng.integers(low=-128, high=128, size=(N,N), dtype=np.int8)
    await send_matrices(dut, A, B)
    C = await receive_matrix(dut)
    await check_matmul(dut, A, B, C)

    A = np.zeros((N, N), dtype=np.int8)
    B = rng.integers(low=-128, high=128, size=(N,N), dtype=np.int8)
    await send_matrices(dut, A, B)
    C = await receive_matrix(dut)
    await check_matmul(dut, A, B, C)

    dut._log.info("Zero and Identity test passed!")

@cocotb.test()
async def test_stalls(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    rng = np.random.default_rng(123)

    await reset_dut(dut)

    A = rng.integers(low=-128, high=128, size=(N,N), dtype=np.int8)
    B = rng.integers(low=-128, high=128, size=(N,N), dtype=np.int8)
    await send_matrices(dut, A, B, rx_stalls=1)
    C = await receive_matrix(dut, tx_backpressure=1)
    await check_matmul(dut, A, B, C)

    dut._log.info("Stalls test passed!")