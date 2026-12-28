`timescale 1ns/1ps

module accelerator_controller #(
    parameter N = 2,
    parameter INDEX_WIDTH = (N > 1) ? $clog2(N) : 1
)(
    input logic signed [7:0] rx,
    input logic drdy,
    input logic clk,
    input logic reset,
    input logic core_busy,
    input logic core_done,
    input logic tx_available,
    input logic signed [31:0] C_data,
    output logic [INDEX_WIDTH-1:0] row,
    output logic [INDEX_WIDTH-1:0] col,
    output logic mat_sel,
    output logic write_enable,
    output logic C_ready,
    output logic core_start,
    output logic core_reset,
    output logic core_enable,
    output logic consume_byte,
    output logic tx_valid,
    output logic signed [7:0] write_data,
    output logic signed [7:0] tx
);

    typedef enum logic [2:0] {
        IDLE,
        LOAD_A,
        LOAD_B,
        RESET_CORE,
        START,
        COMPUTE,
        STORE_C,
        SEND_C
     } state_t;

    state_t state, next;

    localparam COUNT_WIDTH = (N > 1) ? $clog2(N*N) : 1;
    logic [31:0] bytes_loaded;
    logic [31:0] int32_sent;
    logic [1:0] byte_counter;

    always @(*) begin
        next = state;
        case (state)
            IDLE: next = (drdy) ? LOAD_A : IDLE;
            LOAD_A: begin
                if (drdy && bytes_loaded == N*N-1)
                    next = LOAD_B;
                else
                    next = LOAD_A;
            end
            LOAD_B: begin
                if (drdy && bytes_loaded == N*N-1)
                    next = RESET_CORE;
                else
                    next = LOAD_B;
            end
            RESET_CORE: next = START;
            START: next = COMPUTE;
            COMPUTE: begin
                if (core_done)
                    next = STORE_C;
                else
                    next = COMPUTE;
            end
            STORE_C: next = SEND_C;
            SEND_C: begin
                if (tx_available && tx_valid && int32_sent == N*N-1 && byte_counter == 3)
                    next = IDLE;
                else
                    next = SEND_C;
            end
            default: next = IDLE;
        endcase
    end

    always @(posedge clk) begin
        if (reset) begin
            bytes_loaded <= '0;
            int32_sent <= '0;
            byte_counter <= '0;
            row <= '0;
            col <= '0;
            state <= IDLE;
        end else begin
            if (state == LOAD_A || state == LOAD_B) begin
                if (state != next) begin
                    row <= '0;
                    col <= '0;
                    bytes_loaded <= '0;
                end
                else if (drdy) begin
                    bytes_loaded <= bytes_loaded + 1;
                    if (32'(col) == N-1) begin
                        col <= '0;
                        row <= row + 1;
                    end else
                        col <= col + 1;
                end
            end
            else if (state == SEND_C) begin
                if (state != next) begin
                    row <= '0;
                    col <= '0;
                    int32_sent <= '0;
                    byte_counter <= '0;
                end
                else if (tx_available && tx_valid) begin
                    byte_counter <= byte_counter + 1;
                    if (byte_counter == 3) begin
                        int32_sent <= int32_sent + 1;
                        byte_counter <= '0;
                        if (32'(col) == N-1) begin
                            col <= '0;
                            row <= row + 1;
                        end else
                            col <= col + 1;
                    end
                end
            end

            state <= next;
        end
    end

    assign mat_sel = (state == LOAD_B);
    assign write_enable = (drdy && (state == LOAD_A || state == LOAD_B) && !reset);
    assign consume_byte = (drdy && (state == LOAD_A || state == LOAD_B) && !reset);
    assign write_data = rx;
    assign core_reset = (state == RESET_CORE);
    assign core_enable = (state == COMPUTE);
    assign core_start = (state == START);
    assign C_ready = (state == STORE_C);
    assign tx = C_data[byte_counter*8 +: 8];
    assign tx_valid = (state == SEND_C && !reset);
endmodule
