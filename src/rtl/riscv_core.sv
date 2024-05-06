module riscv_core #(
    parameter integer XLEN = 32,
    parameter integer LOG2_XLEN = 5
) (
    input   logic           clk,
    input   logic           rst,
    input   logic[XLEN-1:0] new_pc_addr,
    input   logic           load_pc,
    // output  logic[XLEN-1:0] instr_fetch_addr,
    // output  logic           fetch_instr,
    // input   logic[XLEN-1:0] instr_fetch_value,
    // input   logic           instr_fetch_valid,
    ahb_if.master           i_bus
);

// Instruction fetch
logic[XLEN-1:0] PC;     // TODO add the pc register in instruction fetch
logic[XLEN-1:0] instr;
logic change_pc;
logic[XLEN-1:0] new_pc_value;

// Decoder  
logic [LOG2_XLEN-1:0]   bank_rd_reg1_index;
logic [LOG2_XLEN-1:0]   bank_rd_reg2_index;
logic [LOG2_XLEN-1:0]   bank_wr_reg_index;
logic                   bank_wr_en;
logic                   mux_bank_wr_reg_word;
logic[XLEN-1:0]         alu_word_in_a;
logic[XLEN-1:0]         alu_word_in_b;
OPCODE_ALU              alu_operation;
logic                   mux_alu_word_in_a;
logic                   mux_alu_word_in_b;
logic                   instr_fetch_change_pc;
logic[XLEN-1:0]         instr_fetch_new_pc_value;
logic                   instr_fetch_halt_instr_fetch;

// ALU
logic[XLEN-1:0] alu_word_output;
logic[XLEN-1:0] word_in_a;
logic[XLEN-1:0] word_in_b;

// Bank register
logic[XLEN-1:0]         bank_rd_reg1_word;
logic[XLEN-1:0]         bank_rd_reg2_word;
logic[XLEN-1:0]         bank_wr_reg_word;

// Choose how to change the PC
// always_comb begin
//     change_pc = '0;
//     new_pc_value = '0;
//     if (load_pc) begin
//         change_pc = load_pc;
//         new_pc_value = new_pc_addr;
//     end else begin
//         if (instr_fetch_change_pc) begin
//             change_pc = instr_fetch_change_pc;
//             new_pc_value = instr_fetch_new_pc_value;
//         end
//     end
// end

// Multiplexer for ALU input
always_comb begin
    unique case (mux_alu_word_in_a)
        0: word_in_a = alu_word_in_a;
        1: word_in_a = bank_rd_reg1_word;
        default: word_in_a = '0;
    endcase
end

always_comb begin
    unique case (mux_alu_word_in_b)
        0: word_in_b = alu_word_in_b;
        1: word_in_b = bank_rd_reg2_word;
        default: word_in_b = '0;
    endcase
end

// Multiplexer for bank register write value
always_comb begin
    unique case (mux_bank_wr_reg_word)
        0: bank_wr_reg_word = '0;   //TODO Change once other module can write to the register.
        1: bank_wr_reg_word = alu_word_output;
        default: bank_wr_reg_word = '0;
    endcase
end

instructor_fetch instructor_fetch (
    .clk(clk),
    .rst(rst),
    .instruction(instr),
    .PC(PC),
    // .instr_addr(instr_fetch_addr),
    // .fetch_instr(fetch_instr),
    // .instr_valid(instr_fetch_valid),
    .halt_instr_fetch(instr_fetch_halt_instr_fetch),
    .new_pc_value(instr_fetch_new_pc_value),
    .change_pc(instr_fetch_change_pc),
    .load_pc(load_pc),
    .load_pc_addr(new_pc_addr),
    .i_bus(i_bus)
);

RiscV_integer_registers_state bank_register (
    .clk(clk),
    .rst(rst),
    .rd_reg1_index(bank_rd_reg1_index),
    .rd_reg2_index(bank_rd_reg2_index),
    .wr_reg_index(bank_wr_reg_index),
    .wr_reg_word(bank_wr_reg_word),
    .wr_en(bank_wr_en),
    .rd_reg1_word(bank_rd_reg1_word),
    .rd_reg2_word(bank_rd_reg2_word)
);

ALU alu (
    .clk(clk),
    .rst(rst),
    .word_in_a(word_in_a),
    .word_in_b(word_in_b),
    .operation(alu_operation),
    .word_output(alu_word_output)
);

riscv_decoder decoder (
    .clk(clk),
    .rst(rst),
    .instruction(instr),
    .instr_valid(i_bus.hready),
    .bank_rd_reg1_index(bank_rd_reg1_index),
    .bank_rd_reg2_index(bank_rd_reg2_index),
    .bank_wr_reg_index(bank_wr_reg_index),
    .bank_wr_en(bank_wr_en),
    .mux_bank_wr_reg_word(mux_bank_wr_reg_word),
    .alu_word_in_a(alu_word_in_a),
    .alu_word_in_b(alu_word_in_b),
    .alu_operation(alu_operation),
    .mux_alu_word_in_a(mux_alu_word_in_a),
    .mux_alu_word_in_b(mux_alu_word_in_b),
    .instr_fetch_change_pc(instr_fetch_change_pc),
    .instr_fetch_new_pc_value(instr_fetch_new_pc_value),
    .instr_fetch_halt_instr_fetch(instr_fetch_halt_instr_fetch)
);

endmodule