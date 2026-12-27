import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, FallingEdge

import numpy as np 

# helper functions
async def reset_dut(dut):
    dut.reset.value = 1
    dut.write_enable.value = 0
    dut.C_ready.value = 0
    await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.reset.value = 0

async def write_matrix_memory(dut, A, B, row, col, mat_sel, data):
    dut.reset.value = 0
    dut.write_enable.value = 1
    dut.C_ready.value = 0

    N = len(dut.A)

    if (row < N and col < N and mat_sel == 0):
        A[row][col] = data
    elif (row < N and col < N and mat_sel == 1):
        B[row][col] = data

    dut.row.value = int(row)
    dut.col.value = int(col)
    dut.mat_sel.value = int(mat_sel)
    dut.data.value = int(data)

    await FallingEdge(dut.clk)

    actual_A = np.array([[int(dut.A[i][j].value.to_signed()) for j in range(N)] for i in range(N)], dtype=np.int8)
    actual_B = np.array([[int(dut.B[i][j].value.to_signed()) for j in range(N)] for i in range(N)], dtype=np.int8)

    assert np.array_equal(actual_A, A), f"Write A failed! Expected: {A}, received: {actual_A}"
    assert np.array_equal(actual_B, B), f"Write B failed! Expected: {B}, received: {actual_B}"

    dut.write_enable.value = 0

async def read_matrix_memory(dut, C, row, col):
    dut.reset.value = 0

    dut.row.value = int(row)
    dut.col.value = int(col)
    dut.write_enable.value = 0

    dut.C.value = C.tolist()
    dut.C_ready.value = 1

    N = len(dut.A)

    await FallingEdge(dut.clk)

    expected = C[row][col]
    actual = dut.read_data.value.to_signed()

    assert (actual == expected), f"Read Failed! Expected: {expected}, received: {actual}"

    dut.write_enable.value = 0
    dut.C_ready.value = 0

# tests
@cocotb.test()
async def test_reset(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )   

    await reset_dut(dut)

    dut.reset.value = 0
    dut.write_enable.value = 0

    N = len(dut.A)

    A = np.zeros((N, N), dtype=np.int8)
    B = np.zeros((N, N), dtype=np.int8)

    await read_matrix_memory(dut, np.ones((N,N), dtype=np.int32), 0, 0)

    for i in range(N):
        for j in range(N):
            await write_matrix_memory(dut, A, B, i, j, 0, 1)
            await write_matrix_memory(dut, A, B, i, j, 1, 1)

    dut.reset.value = 1
    await FallingEdge(dut.clk)

    actual_A = np.array([[int(dut.A[i][j].value.to_signed()) for j in range(N)] for i in range(N)], dtype=np.int8)
    actual_B = np.array([[int(dut.B[i][j].value.to_signed()) for j in range(N)] for i in range(N)], dtype=np.int8)
    expected_A = np.zeros((N, N), dtype=np.int8)
    expected_B = np.zeros((N, N), dtype=np.int8)

    assert np.array_equal(actual_A, expected_A), f"Reset A failed! Expected: {expected_A}, received: {actual_A}"
    assert np.array_equal(actual_B, expected_B), f"Reset B failed! Expected: {expected_B}, received: {actual_B}"

    for i in range(N):
        for j in range(N):
            dut.row.value = i
            dut.col.value = j
            
            await FallingEdge(dut.clk)
            assert (dut.read_data.value == 0), f"Reset C failed! At row {i}, col {j}, value is {dut.read_data.value}"

    dut._log.info("Reset test passed!")

@cocotb.test()
async def test_read_random(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    N = len(dut.A)
    rng = np.random.default_rng(123)

    for i in range(100):
        await reset_dut(dut)
        C = rng.integers(low=-2147483648, high=2147483648, size=(N, N), dtype=np.int32)
        row = rng.integers(0, N)
        col = rng.integers(0, N)
        await read_matrix_memory(dut, C, row, col)

    dut._log.info("Random read test passed!")

@cocotb.test()
async def test_write_random(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    await reset_dut(dut)

    N = len(dut.A)
    rng = np.random.default_rng(123)

    A = np.zeros((N, N), dtype=np.int8)
    B = np.zeros((N, N), dtype=np.int8)

    for i in range(100):
        row = rng.integers(0, N)
        col = rng.integers(0, N)
        mat_sel = rng.integers(0, 2)
        data = rng.integers(-128, 128, dtype=np.int8)
        await write_matrix_memory(dut, A, B, row, col, mat_sel, data)

    dut._log.info("Random write test passed!")

@cocotb.test()
async def test_c_ready(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    dut.write_enable.value = 0
    dut.reset.value = 0
    
    await reset_dut(dut)

    N = len(dut.A)

    await read_matrix_memory(dut, np.ones((N, N), dtype=np.int32), 0, 0)

    dut.C.value = np.full((N, N), 2, dtype=np.int32).tolist()

    dut.C_ready.value = 0

    await FallingEdge(dut.clk)

    for i in range(N):
        for j in range(N):
            dut.row.value = i
            dut.col.value = j
            await FallingEdge(dut.clk)
            assert (dut.read_data.value.to_signed() == 1), f"C_ready test failed!"

@cocotb.test()
async def test_out_of_bounds_read(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    dut.write_enable.value = 0
    dut.reset.value = 0
    
    await reset_dut(dut)

    N = len(dut.A)

    if N >= 2**len(dut.row):
        dut._log.info("Skipping because no invalid addresses!")
        return

    await read_matrix_memory(dut, np.ones((N, N), dtype=np.int32), 0, 0)

    dut.row.value = 0
    dut.col.value = N
    await FallingEdge(dut.clk)
    assert (dut.read_data.value.to_signed() == 0), f"Out of bounds read test failed!"

    dut.row.value = N 
    dut.col.value = 0
    await FallingEdge(dut.clk)
    assert (dut.read_data.value.to_signed() == 0), f"Out of bounds read test failed!"

    dut.row.value = N 
    dut.col.value = N
    await FallingEdge(dut.clk)
    assert (dut.read_data.value.to_signed() == 0), f"Out of bounds read test failed!"

    dut.row.value = 0 
    dut.col.value = 0
    await FallingEdge(dut.clk)
    assert (dut.read_data.value.to_signed() == 1), f"Out of bounds read test failed!"

    dut._log.info("Out of bounds read test passed!")

@cocotb.test()
async def test_out_of_bounds_write(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    await reset_dut(dut)

    N = len(dut.A)

    if N >= 2**len(dut.row):
        dut._log.info("Skipping because no invalid addresses!")
        return

    A = np.zeros((N, N), dtype=np.int8)
    B = np.zeros((N, N), dtype=np.int8)
    
    row = 0
    col = N
    mat_sel = 0
    data = 5
    await write_matrix_memory(dut, A, B, row, col, mat_sel, data)

    row = 0
    col = N
    mat_sel = 1
    data = 5
    await write_matrix_memory(dut, A, B, row, col, mat_sel, data)

    row = N
    col = 0
    mat_sel = 0
    data = 5
    await write_matrix_memory(dut, A, B, row, col, mat_sel, data)

    row = N
    col = 0
    mat_sel = 1
    data = 5
    await write_matrix_memory(dut, A, B, row, col, mat_sel, data)

    row = N
    col = N
    mat_sel = 0
    data = 5
    await write_matrix_memory(dut, A, B, row, col, mat_sel, data)

    row = N
    col = N
    mat_sel = 1
    data = 5
    await write_matrix_memory(dut, A, B, row, col, mat_sel, data)

    dut._log.info("Out of bounds write test passed!")