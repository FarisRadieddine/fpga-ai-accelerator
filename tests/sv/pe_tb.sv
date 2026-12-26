`timescale 1ns/1ps

module pe_tb;

    logic clk;
    logic enable;
    logic reset;
    logic signed [7:0] a_in;
    logic signed [7:0] b_in;
    logic signed [7:0] a_out;
    logic signed [7:0] b_out;
    logic signed [31:0] acc;

    pe dut(
        .a_in(a_in),
        .b_in(b_in),
        .enable(enable),
        .reset(reset),
        .clk(clk),
        .a_out(a_out),
        .b_out(b_out),
        .acc(acc)
    );

    initial clk = 0;
    always #5 clk = ~clk;

    task automatic check_pe(
        input logic signed [7:0] a,
        input logic signed [7:0] b,
        input logic ena,
        input logic rst,
        input logic signed [7:0] exp_a_out,
        input logic signed [7:0] exp_b_out,
        input logic signed [31:0] exp_acc
    );

        enable = ena;
        reset = rst;
        a_in = a;
        b_in = b;

        @(negedge clk);

        if (a_out !== exp_a_out)
            $fatal(1, "Expected %0d, received %0d", exp_a_out, a_out);
        
        if (b_out !== exp_b_out)
            $fatal(1, "Expected %0d, received %0d", exp_b_out, b_out);
        
        if (acc !== exp_acc)
            $fatal(1, "Expected %0d, received %0d", exp_acc, acc);
    endtask

    initial begin

        // Reset
        check_pe(
            .a(5),
            .b(3),
            .ena(0),
            .rst(1),
            .exp_a_out(0),
            .exp_b_out(0),
            .exp_acc(0)
        );

        // Pos mul
        check_pe(
            .a(5),
            .b(3),
            .ena(1),
            .rst(0),
            .exp_a_out(5),
            .exp_b_out(3),
            .exp_acc(15)
        );

        // Consecutive accumulation
        check_pe(
            .a(2),
            .b(4),
            .ena(1),
            .rst(0),
            .exp_a_out(2),
            .exp_b_out(4),
            .exp_acc(23)
        );
        check_pe(
            .a(2),
            .b(4),
            .ena(1),
            .rst(0),
            .exp_a_out(2),
            .exp_b_out(4),
            .exp_acc(31)
        );
        check_pe(
            .a(2),
            .b(4),
            .ena(1),
            .rst(0),
            .exp_a_out(2),
            .exp_b_out(4),
            .exp_acc(39)
        );

        // Disable
        check_pe(
            .a(6),
            .b(7),
            .ena(0),
            .rst(0),
            .exp_a_out(2),
            .exp_b_out(4),
            .exp_acc(39)
        );

        // Neg operand
        check_pe(
            .a(-2),
            .b(4),
            .ena(1),
            .rst(0),
            .exp_a_out(-2),
            .exp_b_out(4),
            .exp_acc(31)
        );

        // 2 Neg operand
        check_pe(
            .a(-1),
            .b(-3),
            .ena(1),
            .rst(0),
            .exp_a_out(-1),
            .exp_b_out(-3),
            .exp_acc(34)
        );

        // Zero operand
        check_pe(
            .a(43),
            .b(0),
            .ena(1),
            .rst(0),
            .exp_a_out(43),
            .exp_b_out(0),
            .exp_acc(34)
        );

        // Max product
        check_pe(
            .a(-128),
            .b(-128),
            .ena(1),
            .rst(0),
            .exp_a_out(-128),
            .exp_b_out(-128),
            .exp_acc(16418)
        );

        // Min product
        check_pe(
            .a(127),
            .b(-128),
            .ena(1),
            .rst(0),
            .exp_a_out(127),
            .exp_b_out(-128),
            .exp_acc(162)
        );

        // Reset priority
        check_pe(
            .a(23),
            .b(3),
            .ena(1),
            .rst(1),
            .exp_a_out(0),
            .exp_b_out(0),
            .exp_acc(0)
        );

        // Neg acc
        check_pe(
            .a(-2),
            .b(6),
            .ena(1),
            .rst(0),
            .exp_a_out(-2),
            .exp_b_out(6),
            .exp_acc(-12)
        );

        $display("All tests passed!");
        $finish;
    end

endmodule
