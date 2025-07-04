// Arithmetic Logic Unit and Comparison Logic Unit implementation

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
        SRA: word_output = $signed(word_in_a) >>> num_bit_to_shift; //{{num_bit_to_shift{word_in_a[31]}},word_in_a[31:num_bit_to_shift]};
        default: word_output = 0;
    endcase
end

endmodule : ALU

// Comparison Logic Unit
module CLU #(
    parameter integer XLEN = 32
) (
    input   logic[XLEN-1:0] word_in_a,
    input   logic[XLEN-1:0] word_in_b,
    input   OPCODE_CLU      operation,
    output  logic           word_output
);

always_comb begin 
    word_output = '0;  // maybe to put the new value to 0 not a FSM
    unique case (operation)
        EQ: word_output = word_in_a === word_in_b ? 1'd1 : 1'd0;
        SLT: word_output = $signed(word_in_a) < $signed(word_in_b) ? 1'd1 : 1'd0;
        SLTU: word_output = word_in_a < word_in_b ? 1'd1 : 1'd0;
        GE: word_output = $signed(word_in_a) >= $signed(word_in_b) ? 1'd1 : 1'd0;
        GEU: word_output = word_in_a >= word_in_b ? 1'd1 : 1'd0;
        default: word_output = 0;
    endcase
end
    
endmodule : CLU