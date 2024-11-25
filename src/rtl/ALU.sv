
typedef enum { ADD, SUB, AND, OR, XOR, SLL, SRL, SRA, SLT, SLTU, NOP} OPCODE_ALU;

module ALU #(
    parameter integer XLEN = 32,
    parameter integer LOG2_XLEN = $clog2(XLEN)
) (
    input   logic           clk,
    input   logic           rst,
    input   logic[XLEN-1:0] word_in_a,
    input   logic[XLEN-1:0] word_in_b,
    input   OPCODE_ALU      operation,
    output  logic[XLEN-1:0] word_output
);

logic[XLEN-1:0] temp_output;
logic[LOG2_XLEN-1:0] num_bit_to_shift;

assign num_bit_to_shift = word_in_b[4:0];

always_ff @( posedge clk, rst ) begin
    if (rst) begin
        word_output <= 0;
    end
    else begin
        word_output <= temp_output;
    end
end

always_comb begin 
    temp_output = word_output;  // maybe to put the new value to 0 not a FSM
    unique case (operation)
        ADD: temp_output = word_in_a + word_in_b;
        SUB: temp_output = word_in_a - word_in_b;
        AND: temp_output = word_in_a & word_in_b;
        OR: temp_output = word_in_a | word_in_b;
        XOR: temp_output = word_in_a ^ word_in_b;
        SLL: begin
            // temp_output[31:num_bit_to_shift] = word_in_a[31-num_bit_to_shift:0];
            // temp_output[num_bit_to_shift:0] = '0;
            temp_output = word_in_a << num_bit_to_shift;
        end
        SRL: temp_output = word_in_a >> num_bit_to_shift;
        SRA: temp_output = word_in_a >>> num_bit_to_shift;
        SLT: temp_output = $signed(word_in_a) < $signed(word_in_b) ? 32'd1 : 32'd0;
        SLTU: temp_output = word_in_a < word_in_b ? 32'd1 : 32'd0;
        default: temp_output = 0;
    endcase
end

endmodule : ALU