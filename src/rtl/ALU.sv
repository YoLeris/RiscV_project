
typedef enum { ADD, SUB, AND, OR, XOR, SLL, SRL, SRA } OPCODE_ALU;

module ALU #(
    parameter integer XLEN = 32
) (
    input logic[XLEN-1:0] word_in_a,
    input logic[XLEN-1:0] word_in_b,
    input OPCODE_ALU operation,                // TODO modify type
    input logic rst,
    input logic clk,
    output logic[XLEN-1:0] word_output
);

assign word_output = 0;
always_ff @( posedge clk, rst ) begin
    if (rst) begin
        word_output <= 0;
    end
    else begin
        word_output <= word_in_a + word_in_b;
    end
end

endmodule : ALU