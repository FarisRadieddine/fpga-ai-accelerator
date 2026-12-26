# INT8 Systolic Array Synthesis Benchmark

## Configuration

- FPGA: Sipeed Tang Nano 20K (GW2AR-LV18QN88C8/I7)
- GowinSynthesis
- Operands: Signed INT8
- Accumulators: Signed INT32

## Synthesis Results

### 1x1 Systolic Array

- Processing elements: 1
- DSP primitives: 1
- LUTs: 0
- ALUs: 0
- Fabric registers: 0
- BSRAM: 0
- Logic utilization: 0%
- Estimated Fmax: Not established

### 2x2 Systolic Array

- Processing elements: 4
- DSP primitives: 4
- LUTs: 0
- ALUs: 0
- Fabric registers: 0
- BSRAM: 0
- Logic utilization: 0%
- Estimated Fmax: Not established

### 4x4 Systolic Array

- Processing elements: 16
- DSP primitives: 16
- LUTs: 0
- ALUs: 0
- Fabric registers: 64
- BSRAM: 0
- Logic utilization: 0%
- Estimated Fmax: 219.651 MHz
- Setup slack: +5.447 ns
- Critical path logic levels: 1

### 9x9 Systolic Array

- Processing elements: 81
- DSP primitives: 24
- LUTs: 3,762
- ALUs: 8,493
- Fabric registers: 2,776
- BSRAM: 0
- Logic utilization: 59.10%
- Estimated Fmax: 41.206 MHz
- Setup slack: -14.268 ns
- Critical path logic levels: 33

### 10x10 Systolic Array

- Processing elements: 100
- DSP primitives: 24
- LUTs: 5,016
- ALUs: 11,324
- Fabric registers: 3,680
- BSRAM: 0
- Logic utilization: 78.80%
- Estimated Fmax: 41.206 MHz
- Setup slack: -14.268 ns
- Critical path logic levels: 33

### 11x11 Systolic Array

- Processing elements: 121
- LUTs: 6,402
- ALUs: 14,453
- Total logic: 20,855 / 20,736
- Logic utilization: 100.57%
- Estimated Fmax: Not established

* Synthesis Failed (ERROR RP0006)
The design exceeded the FPGA's logic capacity by 119 units.