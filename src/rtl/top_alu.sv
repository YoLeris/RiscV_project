

module TOP_ALU #(
    parameter integer XLEN = 32,
    parameter integer LOG2_XLEN = 5
) (
    input   logic           rst,
    input   logic[XLEN-1:0] word_in_a,
    input   logic[XLEN-1:0] word_in_b,
    input   OPCODE_ALU      operation,
    output  logic[XLEN-1:0] word_output
);
	logic clk;
	initial clk = 0;
	always #5 clk = ~clk;

    ALU dut_alu  (.*);
    
endmodule