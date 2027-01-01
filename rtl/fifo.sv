`timescale 1ns/1ps

module fifo #(
    parameter DATA_WIDTH = 8,
    parameter DEPTH = 16
) (
    input logic [DATA_WIDTH-1:0] data_in,
    input logic read_en,
    input logic write_en,
    input logic clk,
    input logic reset,
    output logic full,
    output logic empty,
    output logic [DATA_WIDTH-1:0] data_out
);

    logic [DATA_WIDTH-1:0] mem [0:DEPTH-1];

    localparam ADDR_WIDTH = $clog2(DEPTH);

    logic [ADDR_WIDTH:0] read_ptr;
    logic [ADDR_WIDTH:0] write_ptr;

    always @(posedge clk) begin
        if (reset) begin
            read_ptr <= '0;
            write_ptr <= '0;
        end
        else begin
            if (write_en) begin
                if (~full) begin
                    mem[write_ptr[ADDR_WIDTH-1:0]] <= data_in;
                    write_ptr <= write_ptr + 1;
                end
            end
            if (read_en) begin
                if (~empty) begin
                    read_ptr <= read_ptr + 1;
                end
            end
        end 
    end

    assign data_out = mem[read_ptr[ADDR_WIDTH-1:0]];
    assign empty = (read_ptr == write_ptr);
    assign full = (read_ptr[ADDR_WIDTH-1:0] == write_ptr[ADDR_WIDTH-1:0] && read_ptr[ADDR_WIDTH] != write_ptr[ADDR_WIDTH]);

endmodule
