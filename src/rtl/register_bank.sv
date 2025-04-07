// Bank register of the RISCV

localparam NUM_REGISTER = 32;

module RiscV_integer_registers_state #(
    parameter integer XLEN = 32,
    parameter integer LOG2_XLEN = $clog2(XLEN)
) (
    input   logic                   clk,
    input   logic                   rst,
    input   logic[LOG2_XLEN-1:0]    rd_reg1_index,
    input   logic[LOG2_XLEN-1:0]    rd_reg2_index,
    input   logic[LOG2_XLEN-1:0]    wr_reg_index,
    input   logic[XLEN-1:0]         wr_reg_word,
    input   logic                   wr_en,
    input   logic                   pc_increment,
    input   logic                   new_pc,
    input   logic[XLEN-1:0]         new_pc_value,
    output  logic[XLEN-1:0]         rd_reg1_word,
    output  logic[XLEN-1:0]         rd_reg2_word,
    output  logic[XLEN-1:0]         pc
);

logic[XLEN-1:0] next_pc;
logic[XLEN-1:0] register_array[NUM_REGISTER];     // add global parameter for number of register.
logic[XLEN-1:0] new_rd_reg1_word;
logic[XLEN-1:0] new_rd_reg2_word;

assign register_array[0] = '0;

always_ff @( posedge clk, posedge rst ) begin
    if (rst) begin
        pc <= 0;
        rd_reg1_word <= 0;
        rd_reg2_word <= 0;
        for (int i = 0; i < NUM_REGISTER; i++)
            register_array[i] <= '0;
    end
    else begin
        pc <= next_pc;
        rd_reg1_word <= new_rd_reg1_word;
        rd_reg2_word <= new_rd_reg2_word;
        if (wr_en) begin
            register_array[wr_reg_index] <= (wr_reg_index != 0) ? wr_reg_word : '0; // TODO Test if the additional condition is needed for register 0.
        end
    end
end

always_comb begin
    new_rd_reg1_word = '0;
    new_rd_reg2_word = '0;
    next_pc = new_pc        ?   new_pc_value : pc;
    // Do the PC increment (Needed for jump instruction) even after a new pc value
    next_pc = pc_increment  ?   next_pc + XLEN/8  : 
                                next_pc;

    new_rd_reg1_word = register_array[rd_reg1_index];
    
    new_rd_reg2_word = register_array[rd_reg2_index];
end

endmodule