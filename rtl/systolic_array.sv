`timescale 1ns/1ps

module systolic_array #(
    parameter N = 11
)
(
    input logic signed [7:0] a_in [0:N-1],
    input logic signed [7:0] b_in [0:N-1],
    input logic clk,
    input logic enable,
    input logic reset,
    output logic signed [31:0] c_out [0:N-1][0:N-1]
);
    logic signed [7:0] a_wire [0:N-1][0:N-1];
    logic signed [7:0] b_wire [0:N-1][0:N-1];

    genvar i, j;

    generate
        for (i = 0; i < N; i = i + 1) begin : rows
            for (j = 0; j < N; j = j + 1) begin : cols
                pe u_pe (
                    .a_in((j == 0) ? a_in[i] : a_wire[i][j-1]),
                    .b_in((i == 0) ? b_in[j] : b_wire[i-1][j]),
                    .clk(clk),
                    .enable(enable),
                    .reset(reset),
                    .a_out(a_wire[i][j]),
                    .b_out(b_wire[i][j]),
                    .acc(c_out[i][j])
                );
            end
        end
    endgenerate
endmodule
