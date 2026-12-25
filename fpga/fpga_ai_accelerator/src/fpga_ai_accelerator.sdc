//Copyright (C)2014-2026 GOWIN Semiconductor Corporation.
//All rights reserved.
//File Title: Timing Constraints file
//Tool Version: V1.9.11.03 Education 
//Created Time: 2026-12-24 17:42:39
create_clock -name clk -period 10 -waveform {0 5} [get_ports {clk}]
