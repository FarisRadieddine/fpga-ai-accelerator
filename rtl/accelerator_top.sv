`timescale 1ns/1ps

module accelerator_top #(
    parameter N = 2,
    parameter INDEX_WIDTH = (N > 1) ? $clog2(N) : 1
)(
    input logic signed [7:0] rx,
    input logic drdy,
    input logic clk,
    input logic reset,
    input logic tx_available,
    output logic consume_byte,
    output logic tx_valid,
    output logic signed [7:0] tx
);
    logic core_busy;
    logic core_done;
    logic core_start;
    logic core_reset;
    logic core_enable;

    logic signed [7:0] A [0:N-1][0:N-1];
    logic signed [7:0] B [0:N-1][0:N-1];
    logic signed [31:0] C [0:N-1][0:N-1];

    logic [INDEX_WIDTH-1:0] row;
    logic [INDEX_WIDTH-1:0] col;
    logic mat_sel;

    logic write_enable;
    logic C_ready;
    logic signed [31:0] C_data;
    logic signed [7:0] write_data;

    accelerator_controller #(.N(N)) u_accelerator_controller (
        .rx(rx),
        .drdy(drdy),
        .clk(clk),
        .reset(reset),
        .core_busy(core_busy),
        .core_done(core_done),
        .tx_available(tx_available),
        .C_data(C_data),
        .row(row),
        .col(col),
        .mat_sel(mat_sel),
        .write_enable(write_enable),
        .C_ready(C_ready),
        .core_start(core_start),
        .core_reset(core_reset),
        .core_enable(core_enable),
        .consume_byte(consume_byte),
        .tx_valid(tx_valid),
        .write_data(write_data),
        .tx(tx)
    );

    matmul_core #(.N(N)) u_matmul_core (
        .A(A),
        .B(B),
        .clk(clk),
        .reset(core_reset),
        .enable(core_enable),
        .start(core_start),
        .C(C),
        .busy(core_busy),
        .done(core_done)
    );

    matrix_memory #(.N(N)) u_matrix_memory (
        .row(row),
        .col(col),
        .mat_sel(mat_sel),
        .data(write_data),
        .clk(clk),
        .reset(reset),
        .write_enable(write_enable),
        .C_ready(C_ready),
        .C(C),
        .A(A),
        .B(B),
        .read_data(C_data)
    );

endmodule
