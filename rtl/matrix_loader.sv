`timescale 1ns/1ps

module matrix_loader #(
    parameter N = 2
)(
    input logic signed [7:0] A [0:N-1][0:N-1],
    input logic signed [7:0] B [0:N-1][0:N-1],
    input logic reset,
    input logic enable,
    input logic clk,
    input logic start,
    output logic signed [7:0] a_out [0:N-1],
    output logic signed [7:0] b_out [0:N-1],
    output logic busy,
    output logic done
);
    parameter IDLE = 0, RUN = 1, DONE = 2;
    logic [1:0] state, next;

    integer i;

    always @(*) begin
        case (state)
            IDLE: begin
                next = (start) ? RUN : IDLE;
                a_out = '{default: '0};
                b_out = '{default: '0};
            end
            RUN: begin
                for (int n = 0; n < N; n = n + 1) begin
                    a_out[n] = (i - n >= 0 && i - n < N) ? A[n][i-n] : '0;
                    b_out[n] = (i - n >= 0 && i - n < N) ? B[i-n][n] : '0;
                end
                if (enable && i >= (3 * N - 3))
                    next = DONE;
                else
                    next = RUN;
            end
            DONE: begin
                next = IDLE;
                a_out = '{default: '0};
                b_out = '{default: '0};
            end
            default: begin
                next = IDLE;
                a_out = '{default: '0};
                b_out = '{default: '0};
            end

        endcase

    end

    always @(posedge clk) begin
        if (reset) begin
            state <= IDLE;
            i <= 0;
        end else begin
            if (state == IDLE) begin
                i <= 0;
            end
            else if (state == RUN && enable) begin
                i <= i + 1;
            end
            state <= next;
        end
    end

    assign done = (state == DONE);
    assign busy = (state == RUN);

endmodule
