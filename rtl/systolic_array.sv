`timescale 1ns/1ps

module systolic_array(
    input logic signed [7:0] a_in [0:1],
    input logic signed [7:0] b_in [0:1],
    input logic clk,
    input logic enable,
    input logic reset,
    output logic signed [31:0] c_out [0:1][0:1]
);
    logic [7:0] out00 [0:1];
    logic [7:0] out01 [0:1];
    logic [7:0] out10 [0:1];
    logic [7:0] unused_out11 [0:1];

    pe u_pe00 (
        .a_in(a_in[0]),
        .b_in(b_in[0]),
        .clk(clk),
        .enable(enable),
        .reset(reset),
        .a_out(out00[0]),
        .b_out(out00[1]),
        .acc(c_out[0][0])
    );

    pe u_pe01 (
        .a_in(out00[0]),
        .b_in(b_in[1]),
        .clk(clk),
        .enable(enable),
        .reset(reset),
        .a_out(out01[0]),
        .b_out(out01[1]),
        .acc(c_out[0][1])
    );

    pe u_pe10 (
        .a_in(a_in[1]),
        .b_in(out00[1]),
        .clk(clk),
        .enable(enable),
        .reset(reset),
        .a_out(out10[0]),
        .b_out(out10[1]),
        .acc(c_out[1][0])
    );

    pe u_pe11 (
        .a_in(out10[0]),
        .b_in(out01[1]),
        .clk(clk),
        .enable(enable),
        .reset(reset),
        .a_out(unused_out11[0]),
        .b_out(unused_out11[1]),
        .acc(c_out[1][1])
    );

endmodule
