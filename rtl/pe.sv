`timescale 1ns/1ps

module pe (
    input logic signed [7:0] a_in,
    input logic signed [7:0] b_in,
    input logic clk,
    input logic reset,
    input logic enable,
    output logic signed [7:0] a_out,
    output logic signed [7:0] b_out,
    output logic signed [31:0] acc
);

    mac u_mac (
        .in1(a_in),
        .in2(b_in),
        .clk(clk),
        .reset(reset),
        .enable(enable),
        .acc(acc)
    );

    always @(posedge clk) begin
        if (reset) begin
            a_out <= 0;
            b_out <= 0;
        end else if (enable) begin
            a_out <= a_in;
            b_out <= b_in;
        end
    end

endmodule
