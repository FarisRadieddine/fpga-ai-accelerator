`timescale 1ns/1ps

module matrix_memory #(
    parameter N = 2,
    parameter INDEX_WIDTH = (N > 1) ? $clog2(N) : 1
)(
    input logic [INDEX_WIDTH-1:0] row,
    input logic [INDEX_WIDTH-1:0] col,
    input logic mat_sel,
    input logic signed [7:0] data,
    input logic clk,
    input logic reset,
    input logic write_enable,
    input logic C_ready,
    input logic signed [31:0] C [0:N-1][0:N-1],    
    output logic signed [7:0] A [0:N-1][0:N-1],
    output logic signed [7:0] B [0:N-1][0:N-1],
    output logic signed [31:0] read_data
);

    logic signed [31:0] C_mem [0:N-1][0:N-1];

    always @(posedge clk) begin
        if (reset) begin
            A <= '{default: '{default: '0}};
            B <= '{default: '{default: '0}};
            C_mem <= '{default: '{default: '0}};
        end else begin
            if (C_ready) begin
                C_mem <= C;
            end
            if (write_enable) begin
                if (32'(row) < N && 32'(col) < N) begin
                    case (mat_sel)
                        1'b0: begin
                            A[row][col] <= data;
                        end
                        1'b1: begin
                            B[row][col] <= data;
                        end
                    endcase
                end
            end
        end
    end

    assign read_data = (32'(row) < N && 32'(col) < N) ? C_mem[row][col] : '0;
endmodule
