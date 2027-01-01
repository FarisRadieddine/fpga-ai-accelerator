import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, FallingEdge, Timer

import numpy as np

import os

from collections import deque

DATA_WIDTH = int(os.environ["DATA_WIDTH"])
DEPTH = int(os.environ["DEPTH"])

# helper functions
async def reset_dut(dut):
    dut.reset.value = 1
    dut.write_en.value = 0
    dut.read_en.value = 0
    await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.reset.value = 0

async def fifo_read(dut, expected):
    dut.write_en.value = 0
    dut.read_en.value = 1

    assert (dut.empty.value == 0), f"Invalid empty!"
    assert (dut.data_out.value == expected), f"Read failed! Expected: {expected}, received: {dut.data_out.value}"

    await FallingEdge(dut.clk)
    dut.read_en.value = 0

async def fifo_write(dut, data_in):
    dut.write_en.value = 1
    dut.read_en.value = 0

    dut.data_in.value = int(data_in)

    assert (dut.full.value == 0), f"Invalid full!"

    await FallingEdge(dut.clk)
    dut.write_en.value = 0

# tests
@cocotb.test()
async def test_reset(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    await reset_dut(dut)

    assert (dut.empty.value == 1), f"Invalid empty!"
    assert (dut.full.value == 0), f"Invalid full!"

    await fifo_write(dut, 5)
    assert (dut.empty.value == 0), f"Invalid empty!"

    await reset_dut(dut)

    assert (dut.empty.value == 1), f"Invalid empty!"
    assert (dut.full.value == 0), f"Invalid full!"

    await fifo_write(dut, 9)
    await fifo_read(dut, 9)

    dut._log.info("Reset test passed!")

@cocotb.test()
async def test_fifo_order(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    await reset_dut(dut)

    values = [i % (2**DATA_WIDTH) for i in range(DEPTH)]

    for value in values:
        await fifo_write(dut, value)

    assert (dut.full.value == 1), f"Invalid full!"
    assert (dut.empty.value == 0), f"Invalid empty!"

    for value in values:
        await fifo_read(dut, value)

    assert (dut.full.value == 0), f"Invalid full!"
    assert (dut.empty.value == 1), f"Invalid empty!"

    dut._log.info("FIFO order test passed!")

@cocotb.test()
async def test_overflow(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    await reset_dut(dut)

    values = [i % (2**DATA_WIDTH) for i in range(DEPTH)]

    for value in values:
        await fifo_write(dut, value)

    assert (dut.full.value == 1), f"Invalid full!"
    assert (dut.empty.value == 0), f"Invalid empty!"

    dut.data_in.value = -1
    dut.write_en.value = 1

    await FallingEdge(dut.clk)

    dut.write_en.value = 0

    assert (dut.full.value == 1), f"Invalid full!"
    assert (dut.empty.value == 0), f"Invalid empty!"

    for value in values:
        await fifo_read(dut, value)

    assert (dut.full.value == 0), f"Invalid full!"
    assert (dut.empty.value == 1), f"Invalid empty!"

    dut._log.info("Overflow test passed!")

@cocotb.test()
async def test_underflow(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    await reset_dut(dut)

    assert (dut.full.value == 0), f"Invalid full!"
    assert (dut.empty.value == 1), f"Invalid empty!"

    dut.read_en.value = 1
    await FallingEdge(dut.clk)
    dut.read_en.value = 0

    assert (dut.full.value == 0), f"Invalid full!"
    assert (dut.empty.value == 1), f"Invalid empty!"

    await fifo_write(dut, 1)
    await fifo_read(dut, 1)

    assert dut.empty.value == 1
    assert dut.full.value == 0

    dut._log.info("Underflow test passed!")

@cocotb.test()
async def test_wraparound(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    await reset_dut(dut)

    for _ in range(3):
        values = [i % (2**DATA_WIDTH) for i in range(DEPTH)]

        for value in values:
            await fifo_write(dut, value)

        for r in range(DEPTH//2):
            await fifo_read(dut, values[r])

        for w in range(DEPTH//2):
            await fifo_write(dut, values[w])

        assert dut.full.value == 1
        assert dut.empty.value == 0

        expected = values[DEPTH//2:] + values[:DEPTH//2]

        for value in expected:
            await fifo_read(dut, value)
        
        assert(dut.full.value == 0), f"Invalid full!"
        assert (dut.empty.value == 1), f"Invalid empty!"

    dut._log.info("Wraparound test passed!")

@cocotb.test()
async def test_simultaneous(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    await reset_dut(dut)

    await fifo_write(dut, 5)

    dut.write_en.value = 1
    dut.read_en.value = 1
    dut.data_in.value = 6

    await FallingEdge(dut.clk)
    dut.write_en.value = 0
    dut.read_en.value = 0

    assert (dut.data_out.value == 6), f"Invalid write! Expected: 6, received: {dut.data_out.value}"

    await fifo_read(dut, 6)

    assert (dut.empty.value == 1), f"FIFO not empty!"

    dut._log.info("Simultaneous test passed!")

@cocotb.test()
async def test_random(dut):
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    await reset_dut(dut)

    rng = np.random.default_rng(123)

    queue = deque()

    for _ in range(1000):
        read_en = int(rng.integers(0, 2))
        write_en = int(rng.integers(0, 2))
        data_in = int(rng.integers(0, 2**DATA_WIDTH))

        dut.read_en.value = read_en
        dut.write_en.value = write_en
        dut.data_in.value = data_in

        empty = (len(queue) == 0)
        full = (len(queue) == DEPTH)

        if read_en and not empty:
            expected = queue.popleft()
            assert (dut.data_out.value == expected), f"Incorrect read! Expected: {expected}, received: {dut.data_out.value}"
        if write_en and not full:
            queue.append(data_in)

        await FallingEdge(dut.clk)

        assert (dut.empty.value == (len(queue)==0)), "Invalid empty!"
        assert (dut.full.value == (len(queue)==DEPTH)), "Invalid full!"

        if queue:
            assert (dut.data_out.value == queue[0]), "Invalid FIFO head!"

    dut._log.info("Random test passed!")