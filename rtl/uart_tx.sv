`timescale 1ns/1ps

module uart_tx #(
    parameter CLK_FREQ = 27_000_000,
    parameter BAUD_RATE = 115_200
)(
    input logic [7:0] data,
    input logic clk,
    input logic reset,
    input logic enable,
    output logic busy,
    output logic tx
);

    typedef enum logic [1:0] {
        IDLE,
        START,
        DATA,
        STOP
    } state_t;

    state_t state, next;

    localparam CLKS_PER_BIT = CLK_FREQ / BAUD_RATE;
    logic [2:0] bits_sent;
    logic [$clog2(CLKS_PER_BIT)-1:0] cycles;
    logic [7:0] byte_to_send;

    always @(*) begin
        case (state)
            IDLE: begin
                if (enable)
                    next = START;
                else
                    next = IDLE;
            end
            START: begin
                if (32'(cycles) >= CLKS_PER_BIT - 1)
                    next = DATA;
                else
                    next = START;
            end
            DATA: begin
                if (bits_sent >= 7 && 32'(cycles) >= CLKS_PER_BIT - 1)
                    next = STOP;
                else
                    next = DATA;
            end
            STOP: begin
                if (32'(cycles) >= CLKS_PER_BIT - 1)
                    next = IDLE;
                else
                    next = STOP;
            end
        endcase
    end

    always @(posedge clk) begin
        if (reset) begin
            state <= IDLE;
            bits_sent <= 0;
            cycles <= 0;
        end
        else begin
            state <= next;

            if (state != next)
                cycles <= 0;
            else if (state != IDLE) begin
                cycles <= cycles + 1;
            end

            if (state == IDLE) begin
                if (enable) 
                    byte_to_send <= data;
            end
            else if (state == DATA) begin
                if (32'(cycles) >= CLKS_PER_BIT - 1) begin
                    bits_sent <= bits_sent + 1;
                    cycles <= 0;
                end
            end
        end
    end

    assign busy = (state != IDLE);
    assign tx = (state == IDLE || state == STOP) ? 1 : (state == DATA) ? byte_to_send[bits_sent] : 0;

endmodule
