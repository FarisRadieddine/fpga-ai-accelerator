`timescale 1ns/1ps

module mac_tb;

    logic clk;
    logic enable;
    logic reset;
    logic signed [7:0] in1;
    logic signed [7:0] in2;
    logic signed [31:0] acc;

    mac dut (
        .in1(in1),
        .in2(in2),
        .enable(enable),
        .reset(reset),
        .clk(clk),
        .acc(acc)
    );

    initial clk = 0;
    always #5 clk = ~clk;

    task automatic check_mac(
        input logic signed [7:0] a,
        input logic signed [7:0] b,
        input logic rst,
        input logic ena,
        input logic signed [31:0] expected
    );

        in1 = a;
        in2 = b;
        reset = rst;
        enable = ena;

        @(negedge clk);

        if (acc !== expected)
            $fatal(1, "Expected %0d, received %0d", expected, acc);
    endtask

    initial begin
        
        // Reset
        check_mac(5, 7, 1, 0, 0);

        // Pos mult
        check_mac(5, 7, 0, 1, 35);

        // Consecutive accumulation
        check_mac(2, 3, 0, 1, 41);
        check_mac(2, 3, 0, 1, 47);
        check_mac(2, 3, 0, 1, 53);

        // Disable
        check_mac(2, 3, 0, 0, 53);

        // Neg operand
        check_mac(-2, 3, 0, 1, 47);

        // 2 Neg operand
        check_mac(-3, -1, 0, 1, 50);

        // Zero mult
        check_mac(0, 31, 0, 1, 50);

        // Max product
        check_mac(-128, -128, 0, 1, 16434);

        // Min product
        check_mac(-128, 127, 0, 1, 178);

        // Reset priority
        check_mac(5, 2, 1, 1, 0);

        // Neg acc
        check_mac(-5, 3, 0, 1, -15);

        $display("All tests passed!");
        $finish;
    end

endmodule
