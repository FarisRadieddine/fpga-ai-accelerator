`timescale 1ns/1ps

module matmul_core #(
    parameter N = 2
)(
    input logic signed [7:0] A [0:N-1][0:N-1],
    input logic signed [7:0] B [0:N-1][0:N-1],
    input logic clk,
    input logic reset,
    input logic enable,
    input logic start,
    output logic signed [31:0] C [0:N-1][0:N-1],
    output logic busy,
    output logic done
);

    logic signed [7:0] a_out [0:N-1];
    logic signed [7:0] b_out [0:N-1];

    matrix_loader #(.N(N)) u_matrix_loader (
        .A(A),
        .B(B),
        .reset(reset),
        .enable(enable),
        .clk(clk),
        .start(start),
        .a_out(a_out),
        .b_out(b_out),
        .busy(busy),
        .done(done)
    );

    systolic_array #(.N(N)) u_systolic_array (
        .a_in(a_out),
        .b_in(b_out),
        .reset(reset),
        .enable(enable && busy),
        .clk(clk),
        .c_out(C)
    );

endmodule
