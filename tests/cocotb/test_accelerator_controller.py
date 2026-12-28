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
    dut.core_busy.value = 0
    dut.core_done.value = 0
    dut.tx_available.value = 0
    dut.rx.value = 0
    dut.C_data.value = 0
    await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.reset.value = 0

async def check_load(dut, A, B, rx_stalls=0):
    dut.reset.value = 0
    
    N = len(A)
    
    dut.drdy.value = 1
    await FallingEdge(dut.clk)

    for i in range(N):
        for j in range(N):
            dut.rx.value = int(A[i][j])

            if (rx_stalls and i == N//2):
                dut.drdy.value = 0
                await Timer(1, unit="ns")

                for _ in range(10):
                    assert (dut.row.value == i), f"Load failed due to incorrect row, at row {i}, col {j}"
                    assert (dut.col.value == j), f"Load failed due to incorrect col, at row {i}, col {j}"
                    assert (dut.write_enable.value == 0), f"Write enable incorrect during rx stall!"
                    assert (dut.consume_byte.value == 0), f"Consume byte incorrect during rx stall!"
                    await FallingEdge(dut.clk)
                
                dut.drdy.value = 1

            await Timer(1, unit="ns")

            assert (dut.write_data.value.to_signed() == int(A[i][j])), f"Load failed at row {i}, col {j}"
            assert (dut.row.value == i), f"Load failed due to incorrect row, at row {i}, col {j}"
            assert (dut.col.value == j), f"Load failed due to incorrect col, at row {i}, col {j}"
            assert (dut.mat_sel.value == 0), f"Mat_sel incorrect when loading Matrix A"
            assert (dut.write_enable.value == 1), f"Write enable incorrect when loading Matrix A"
            assert (dut.consume_byte.value == 1), f"Consume byte incorrect when loading Matrix A"

            await FallingEdge(dut.clk)
    
    for i in range(N):
        for j in range(N):
            dut.rx.value = int(B[i][j])
            await Timer(1, unit="ns")

            assert (dut.write_data.value.to_signed() == int(B[i][j])), f"Load failed at row {i}, col {j}"
            assert (dut.row.value == i), f"Load failed due to incorrect row, at row {i}, col {j}"
            assert (dut.col.value == j), f"Load failed due to incorrect col, at row {i}, col {j}"
            assert (dut.mat_sel.value == 1), f"Mat_sel incorrect when loading Matrix B"
            assert (dut.write_enable.value == 1), f"Write enable incorrect when loading Matrix B"
            assert (dut.consume_byte.value == 1), f"Consume byte incorrect when loading Matrix B"

            await FallingEdge(dut.clk)

    dut.drdy.value = 0

async def check_compute_and_send(dut, C, tx_backpressure=0):
    dut.reset.value = 0
    dut.core_done.value = 0
    dut.tx_available.value = 0

    N = len(C)

    assert (dut.core_reset.value == 1), f"Failed to reset core!"
    assert (dut.core_start.value == 0), f"Core was prematurely started!"
    assert (dut.core_enable.value == 0), f"Core was prematurely enabled!"
    await FallingEdge(dut.clk)
    assert (dut.core_reset.value == 0), f"Failed to pulse core_reset!"
    assert (dut.core_start.value == 1), f"Failed to start core!"
    assert (dut.core_enable.value == 0), f"Core was prematurely enabled!"
    await FallingEdge(dut.clk)
    assert (dut.core_start.value == 0), f"Failed to pulse core_start!"
    assert (dut.core_enable.value == 1), f"Failed to enable core!"

    for _ in range(3*N - 2):
        assert (dut.core_enable.value == 1), f"Core was prematurely disabled!"
        assert (dut.C_ready.value == 0), f"C_ready was prematurely toggled!"
        await FallingEdge(dut.clk)

    dut.core_done.value = 1
    await FallingEdge(dut.clk)
    dut.core_done.value = 0
    assert (dut.C_ready.value == 1), f"C_ready did not toggle!"

    await FallingEdge(dut.clk)
    assert (dut.C_ready.value == 0), f"Failed to pulse C_ready!"
    
    dut.tx_available.value = 1

    for i in range(N):
        for j in range(N):
            dut.C_data.value = int(C[i][j])
            for b in range(4):
                expected = (C[i][j] >> b * 8)
                expected &= 255

                if (tx_backpressure and i == N-1 and j == N-1 and b == 3):
                    dut.tx_available.value = 0
                    await Timer(1, unit="ns")

                    for _ in range(10):
                        assert (dut.tx_valid.value == 1), f"tx_valid was not toggled!"
                        assert (dut.tx.value.to_unsigned() == expected), f"tx failed to remain unchanged during tx backpressure!"
                        assert (dut.row.value == i), f"Send failed due to incorrect row, at row{i}, col {j}, byte {b}"
                        assert (dut.col.value == j), f"Send failed due to incorrect col, at row{i}, col {j}, byte {b}"
                        await FallingEdge(dut.clk)

                    dut.tx_available.value = 1

                await Timer(1, unit="ns")

                assert (dut.tx_valid.value == 1), f"tx_valid was not toggled!"
                assert (dut.tx.value.to_unsigned() == expected), f"Send failed at row {i}, col {j}, byte {b}"
                assert (dut.row.value == i), f"Send failed due to incorrect row, at row{i}, col {j}, byte {b}"
                assert (dut.col.value == j), f"Send failed due to incorrect col, at row{i}, col {j}, byte {b}"
                assert (dut.core_enable.value == 0), f"Core incorrectly enabled!"

                await FallingEdge(dut.clk)
    
    assert (dut.tx_valid.value == 0), f"tx_valid failed to reset!"
    assert (dut.row.value == 0), f"Row failed to reset!"
    assert (dut.col.value == 0), f"Col failed to reset!"
    dut.tx_available.value = 0

#test
@cocotb.test()
async def test_random_consecutive_transactions(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    rng = np.random.default_rng(123)

    await reset_dut(dut)

    for _ in range(100):
        A = rng.integers(low=-128, high=128, size=(N, N), dtype=np.int8)
        B = rng.integers(low=-128, high=128, size=(N, N), dtype=np.int8)
        C = rng.integers(low=-2147483648, high=2147483648, size=(N, N), dtype=np.int32)
        await check_load(dut, A, B)
        await check_compute_and_send(dut, C)

    dut._log.info("Random consecutive transactions test passed!")


@cocotb.test()
async def test_stalls(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    await reset_dut(dut)
    
    rng = np.random.default_rng(123)

    A = rng.integers(low=-128, high=128, size=(N, N), dtype=np.int8)
    B = rng.integers(low=-128, high=128, size=(N, N), dtype=np.int8)
    C = rng.integers(low=-2147483648, high=2147483648, size=(N, N), dtype=np.int32)

    await check_load(dut, A, B, rx_stalls=1)
    await check_compute_and_send(dut, C, tx_backpressure=1)

    dut._log.info("Stalls test passed!")

