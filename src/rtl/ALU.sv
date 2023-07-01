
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

logic[XLEN-1:0] temp_output;

always_ff @( posedge clk, rst ) begin
    if (rst) begin
        word_output <= 0;
    end
    else begin
        word_output <= temp_output;
    end
end

always_comb begin 
    temp_output = word_output;
    unique case (operation)
        ADD: temp_output = word_in_a + word_in_b;
        SUB: temp_output = word_in_a - word_in_b;
        OR: temp_output = word_in_a | word_in_b;
        AND: temp_output = word_in_a & word_in_b;
        XOR: temp_output = word_in_a ^ word_in_b;
        default: temp_output = 0;
    endcase
end

endmodule : ALU