
module TOP_MODULE #(
    parameter integer XLEN = 32,
    parameter integer LOG2_XLEN = 5
) (
    input   logic[LOG2_XLEN-1:0]    rd_reg1_index,
    input   logic[LOG2_XLEN-1:0]    rd_reg2_index,
    input   logic[LOG2_XLEN-1:0]    wr_reg_index,
    input   logic[XLEN-1:0]         wr_reg_word,
    input   logic                   wr_en,
    output  logic[XLEN-1:0]         rd_reg1_word,
    output  logic[XLEN-1:0]         rd_reg2_word
);
	logic clk;
    logic rst;
	initial clk = 0;
	always #5 clk = ~clk;

    initial begin
        rst = 1;
        @(posedge clk)
        @(posedge clk)
        @(negedge clk)
        rst = 0;
    end

    RiscV_integer_registers_state dut (.*);
    
endmodule