`timescale 1ns/1ps

module mac (
    input logic signed [7:0] in1,
    input logic signed [7:0] in2,
    input logic reset,
    input logic enable,
    input logic clk,
    output logic signed [31:0] acc
);

    always_ff @(posedge clk) begin
        if (reset)
            acc <= 0;
        else if (enable)
            acc <= acc + (in1 * in2);
    end

endmodule
