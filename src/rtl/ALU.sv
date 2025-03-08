
typedef enum { ADD, SUB, AND, OR, XOR, SLL, SRL, SRA, SLT, SLTU, NOP} OPCODE_ALU;

module ALU #(
    parameter integer XLEN = 32,
    parameter integer LOG2_XLEN = $clog2(XLEN)
) (
    input   logic[XLEN-1:0] word_in_a,
    input   logic[XLEN-1:0] word_in_b,
    input   OPCODE_ALU      operation,
    output  logic[XLEN-1:0] word_output
);

logic[LOG2_XLEN-1:0] num_bit_to_shift;

assign num_bit_to_shift = word_in_b[4:0];

always_comb begin 
    word_output = '0;  // maybe to put the new value to 0 not a FSM
    unique case (operation)
        ADD: word_output = word_in_a + word_in_b;
        SUB: word_output = word_in_a - word_in_b;
        AND: word_output = word_in_a & word_in_b;
        OR: word_output = word_in_a | word_in_b;
        XOR: word_output = word_in_a ^ word_in_b;
        SLL: word_output = word_in_a << num_bit_to_shift;
        SRL: word_output = word_in_a >> num_bit_to_shift;
        SRA: word_output = word_in_a >>> num_bit_to_shift;
        SLT: word_output = $signed(word_in_a) < $signed(word_in_b) ? 32'd1 : 32'd0;
        SLTU: word_output = word_in_a < word_in_b ? 32'd1 : 32'd0;
        default: word_output = 0;
    endcase
end

endmodule : ALU