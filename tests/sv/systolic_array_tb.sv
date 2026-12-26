`timescale 1ns/1ps

module systolic_array_tb;

    logic clk;
    logic enable;
    logic reset;

    logic signed [7:0] a_in [0:1];
    logic signed [7:0] b_in [0:1];
    logic signed [31:0] c_out [0:1][0:1];

    systolic_array dut(
        .a_in(a_in),
        .b_in(b_in),
        .enable(enable),
        .reset(reset),
        .clk(clk),
        .c_out(c_out)
    );

    initial clk = 0;
    always #5 clk = ~clk;

    task automatic check_systolic_array(
        input logic signed [7:0] arr1 [0:1][0:1],
        input logic signed [7:0] arr2 [0:1][0:1],
        input logic rst,
        input logic ena,
        input logic pause_midway = 0,
        input logic signed [31:0] exp_c_out [0:1][0:1]
    );
        logic signed [31:0] c_out_cpy [0:1][0:1];
       
        reset = rst;
        enable = ena;

        a_in = '{arr1[0][0], 0};
        b_in = '{arr2[0][0], 0};

        @(negedge clk);

        a_in = '{arr1[0][1], arr1[1][0]};
        b_in = '{arr2[1][0], arr2[0][1]};

        @(negedge clk);

        c_out_cpy = c_out;
        if (pause_midway) begin
            enable = 0;
            repeat(3) @(negedge clk);

            if (c_out !== c_out_cpy)
                $fatal(1, "Expected: %p, received %p", c_out_cpy, c_out);
            
            enable = 1;
        end

        a_in = '{0, arr1[1][1]};
        b_in = '{0, arr2[1][1]};

        @(negedge clk);

        a_in = '{0, 0};
        b_in = '{0, 0};

        @(negedge clk);

        if (c_out !== exp_c_out)
            $fatal(1, "Expected: %p, received %p", exp_c_out, c_out);
    endtask

    task automatic reset_array;
        reset = 1;

        @(negedge clk);

        reset = 0;
    endtask

    initial begin

        // Reset
        check_systolic_array(
            .arr1('{'{13, 4}, '{3, 2}}),
            .arr2('{'{1, 3}, '{2, 4}}),
            .rst(1),
            .ena(0),
            .exp_c_out('{'{0, 0}, '{0, 0}})
        );

        // Pos matrices
        check_systolic_array(
            .arr1('{'{1, 3}, '{2, 4}}),
            .arr2('{'{2, 3}, '{3, 1}}),
            .rst(0),
            .ena(1),
            .exp_c_out('{'{11, 6}, '{16, 10}})
        );

        reset_array();

        // Neg matrices
        check_systolic_array(
            .arr1('{'{-1, 3}, '{2, -4}}),
            .arr2('{'{2, 3}, '{-3, 1}}),
            .rst(0),
            .ena(1),
            .exp_c_out('{'{-11, 0}, '{16, 2}})
        );

        reset_array();

        // Identity mult
        check_systolic_array(
            .arr1('{'{2, -4}, '{1, 6}}),
            .arr2('{'{1, 0}, '{0, 1}}),
            .rst(0),
            .ena(1),
            .exp_c_out('{'{2, -4}, '{1, 6}})
        );

        reset_array();

        // Zero mult
        check_systolic_array(
            .arr1('{'{2, -4}, '{1, 6}}),
            .arr2('{'{0, 0}, '{0, 0}}),
            .rst(0),
            .ena(1),
            .exp_c_out('{'{0, 0}, '{0, 0}})
        );

        reset_array();

        // Extreme values
        check_systolic_array(
            .arr1('{'{-128, -1}, '{127, 3}}),
            .arr2('{'{9, 127}, '{127, -128}}),
            .rst(0),
            .ena(1),
            .exp_c_out('{'{-1279, -16128}, '{1524, 15745}})
        );

        reset_array();

        // Pausing midway
        check_systolic_array(
            .arr1('{'{2, 9}, '{-3, 3}}),
            .arr2('{'{4, 5}, '{-4, -99}}),
            .rst(0),
            .ena(1),
            .pause_midway(1),
            .exp_c_out('{'{-28, -881}, '{-24, -312}})
        );

        $display("All tests passed!");
        $finish;
    end

endmodule
