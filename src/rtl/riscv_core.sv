// Main module of the RISCV core

module riscv_core #(
    parameter integer XLEN = 32,
    parameter integer ADDR_WIDTH=32,
    parameter integer LOG2_XLEN = 5
) (
    input   logic               clk,
    input   logic               rst,
    input   logic[XLEN-1:0]     new_pc_addr,    // Unused at the moment
    input   logic               load_pc,        // Unused at the moment
    ahb_if_subordinate.slave    i_bus,
    ahb_if_manager.master       d_bus
);

// Instruction fetch
logic[XLEN-1:0] instr;
logic[XLEN-1:0] instr_pc;
ahb_if_manager #(.ADDR_WIDTH(XLEN), .DATA_WIDTH(XLEN)) i_bus_man ();

// Decoder  
logic[XLEN-1:0]         instruction;
logic[LOG2_XLEN-1:0]    bank_rd_reg1_index;
logic[LOG2_XLEN-1:0]    bank_rd_reg2_index;
logic[LOG2_XLEN-1:0]    bank_wr_reg_index;
logic[XLEN-1:0]         bank_wr_value;
logic                   bank_wr_en;
MUX_BANK_TYPE           mux_bank_wr_reg_word;
logic[XLEN-1:0]         alu_word_in_a;
logic[XLEN-1:0]         alu_word_in_b;
OPCODE_ALU              alu_operation;
MUX_ALU_TYPE            mux_alu_word_in_a;
MUX_ALU_TYPE            mux_alu_word_in_b;
logic                   instr_fetch_change_pc;
logic[XLEN-1:0]         instr_fetch_new_pc_value;
logic                   halt_instr_fetch;
logic[ADDR_WIDTH-1:0]   lsu_imm_address;
OPCODE_CLU              clu_operation;
logic[XLEN-1:0]         clu_word_in_a_dec;
logic[XLEN-1:0]         clu_word_in_b_dec;
MUX_ALU_TYPE            mux_clu_word_in_a;
MUX_ALU_TYPE            mux_clu_word_in_b;
logic                   instr_fetch_jump; // Indicate that a jump instruction is on the EX stage to change the PC
logic                   instr_fetch_branch; // Indicate that a branch instruction is on the EX stage to change the PC
logic[ADDR_WIDTH-1:0]   pc_add_immediate; // Immediate value to add to the PC
logic[ADDR_WIDTH-1:0]   pc_add_instr_addr; // PC of the instruction
logic                   is_pc_add_reg; // Indicate if the immediate value is a register value or an immediate value
logic[XLEN-1:0]         new_pc_value;
logic jump_ignore_instruction; // Indicate that the instruction should be ignored due to the jump being performed
logic branch_flush_pipeline; // Indicate that the branch is taken and the pipeline needs to be flushed
logic taking_branch; // Indicate that a branch is taken
logic stall_pipeline; // Indicate that the pipeline is stalled and the PC should not be increased

// ALU
logic[XLEN-1:0] alu_word_output, temp_alu_word_output;
logic[XLEN-1:0] word_in_a;
logic[XLEN-1:0] word_in_b;

// CLU
logic clu_word_output, temp_clu_word_output;
logic[XLEN-1:0] clu_word_in_a;
logic[XLEN-1:0] clu_word_in_b;
logic invert_clu_result;

// Bank register
logic[XLEN-1:0] bank_rd_reg1_word;
logic[XLEN-1:0] bank_rd_reg2_word;
logic[XLEN-1:0] bank_wr_reg_word;
logic[XLEN-1:0] pc;

// LSU
logic[ADDR_WIDTH-1:0]       lsu_address;
logic[$clog2(XLEN/8)-1:0]   lsu_bytes_copied;
logic                       lsu_write_op;
logic                       lsu_sign_extension;
logic[XLEN-1:0]             lsu_write_data;
logic                       mux_lsu_write_data;
logic                       lsu_start_transaction;
logic                       mux_lsu_use_addr_adder;
logic[XLEN-1:0]             lsu_read_data;

// Instruction Multiplexor
ahb_if_multiplexor #(.ADDR_WIDTH(XLEN), .DATA_WIDTH(XLEN), .SUBORDINATE_NB(1)) i_bus_mult ();

// Instruction Bus assignement
assign i_bus_mult.hsel = 1'b1;
assign i_bus_mult.hrdata_sub[0] = i_bus.hrdata;
assign i_bus_mult.hresp_sub[0] = i_bus.hresp;
assign i_bus_mult.hreadyout[0] = i_bus.hreadyout;

assign i_bus.haddr = i_bus_man.haddr;
assign i_bus.hsize = i_bus_man.hsize;
assign i_bus.hwdata = i_bus_man.hwdata;
assign i_bus.hwstrb = i_bus_man.hwstrb;
assign i_bus.htrans = i_bus_man.htrans;
assign i_bus.hwrite = i_bus_man.hwrite;
assign i_bus.hready = i_bus_mult.hready;

assign i_bus_man.hrdata = i_bus_mult.hrdata;
assign i_bus_man.hready = i_bus_mult.hready;
assign i_bus_man.hresp = i_bus_mult.hresp;

// Multiplexer for ALU input
always_comb begin
    unique case (mux_alu_word_in_a)
        IMM_VAL: word_in_a = alu_word_in_a;
        REG_VAL: word_in_a = bank_rd_reg1_word;
        default: word_in_a = '0;
    endcase
end

always_comb begin
    unique case (mux_alu_word_in_b)
        IMM_VAL: word_in_b = alu_word_in_b;
        REG_VAL: word_in_b = bank_rd_reg2_word;
        default: word_in_b = '0;
    endcase
end

// Multiplexer for CLU input
always_comb begin
    unique case (mux_clu_word_in_a)
        IMM_VAL: clu_word_in_a = clu_word_in_a_dec;
        REG_VAL: clu_word_in_a = bank_rd_reg1_word;
        default: clu_word_in_a = '0;
    endcase
end

always_comb begin
    unique case (mux_clu_word_in_b)
        IMM_VAL: clu_word_in_b = clu_word_in_b_dec;
        REG_VAL: clu_word_in_b = bank_rd_reg2_word;
        default: clu_word_in_b = '0;
    endcase
end

// Multiplexer for bank register write value
always_comb begin
    unique case (mux_bank_wr_reg_word)
        DECODER_VAL: bank_wr_reg_word = bank_wr_value;
        ALU_VAL: bank_wr_reg_word = alu_word_output;
        CLU_VAL: bank_wr_reg_word = {31'h0, clu_word_output};
        LSU_VAL: bank_wr_reg_word = lsu_read_data;
        EARLY_ALU_VAL: bank_wr_reg_word =  temp_alu_word_output;
        default: bank_wr_reg_word = '0;
    endcase
end

// LSU address calculation
// TODO Move this addition to the ALU
assign lsu_address = mux_lsu_use_addr_adder ? lsu_imm_address + bank_rd_reg1_word : 0;

// LSU Write data selection
assign lsu_write_data = mux_lsu_write_data ? bank_rd_reg2_word : '0;

assign taking_branch = branch_flush_pipeline ? '0 : instr_fetch_branch & (invert_clu_result ^ temp_clu_word_output);
assign instr_fetch_change_pc = branch_flush_pipeline ? '0 : instr_fetch_jump | taking_branch;
assign new_pc_value = pc_add_immediate + (is_pc_add_reg ? bank_rd_reg1_word : pc_add_instr_addr);
assign instruction = jump_ignore_instruction | branch_flush_pipeline ? '0 : instr;

always_ff @( posedge clk, rst ) begin
    if (rst) begin
        branch_flush_pipeline <= '0;
    end
    else begin
        branch_flush_pipeline <= taking_branch;
    end
end

instructor_fetch instructor_fetch (
    .clk(clk),
    .rst(rst),
    .instruction(instr),
    .instr_pc(instr_pc),
    .pc_from_alu(new_pc_value),
    .change_pc(instr_fetch_change_pc),
    .halt_instr_fetch(instr_fetch_change_pc ? '0: stall_pipeline),
    .i_bus(i_bus_man)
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
    .word_in_a(word_in_a),
    .word_in_b(word_in_b),
    .operation(alu_operation),
    .word_output(temp_alu_word_output)
);

// ALU Synchronisation with the clock
always_ff @( posedge clk, rst ) begin
    if (rst) begin
        alu_word_output <= 0;
    end
    else begin
        alu_word_output <= temp_alu_word_output;
    end
end

CLU clu (
    .word_in_a(clu_word_in_a),
    .word_in_b(clu_word_in_b),
    .operation(clu_operation),
    .word_output(temp_clu_word_output)
);

// ALU Synchronisation with the clock
always_ff @( posedge clk, rst ) begin
    if (rst) begin
        clu_word_output <= 0;
    end
    else begin
        clu_word_output <= invert_clu_result ^ temp_clu_word_output;
    end
end

LSU lsu (
    .clk(clk),
    .rst(rst),
    .address(lsu_address),
    .bytes_copied(lsu_bytes_copied),
    .write_op(lsu_write_op),    // 1 for write, 0 for read
    .sign_extension(lsu_sign_extension), // 1 for signed, 0 for unsigned
    .write_data(lsu_write_data),
    .start_transaction(branch_flush_pipeline ? '0 : lsu_start_transaction),
    .read_data(lsu_read_data),
    .load_store_done(),
    .load_store_started(),
    .misaligned_access_execption(),
    .bus(d_bus)
);

riscv_decoder decoder (
    .clk(clk),
    .rst(rst),
    .instruction(instruction),
    .instr_pc(instr_pc),
    .bank_rd_reg1_index(bank_rd_reg1_index),
    .bank_rd_reg2_index(bank_rd_reg2_index),
    .bank_wr_reg_index(bank_wr_reg_index),
    .bank_wr_value(bank_wr_value),
    .bank_wr_en(bank_wr_en),
    .mux_bank_wr_reg_word(mux_bank_wr_reg_word),
    .alu_word_in_a(alu_word_in_a),
    .alu_word_in_b(alu_word_in_b),
    .alu_operation(alu_operation),
    .mux_alu_word_in_a(mux_alu_word_in_a),
    .mux_alu_word_in_b(mux_alu_word_in_b),
    .clu_word_in_a(clu_word_in_a_dec),
    .clu_word_in_b(clu_word_in_b_dec),
    .clu_operation(clu_operation),
    .mux_clu_word_in_a(mux_clu_word_in_a),
    .mux_clu_word_in_b(mux_clu_word_in_b),
    .invert_clu_result(invert_clu_result),
    .is_pc_add_reg(is_pc_add_reg),
    .pc_add_immediate(pc_add_immediate),
    .pc_add_instr_addr(pc_add_instr_addr),
    .jump_instruction(instr_fetch_jump),
    .branch_instruction(instr_fetch_branch),
    .jump_ignore_instruction(jump_ignore_instruction),
    .branch_flush_pipeline(branch_flush_pipeline),
    .stall_pipeline(stall_pipeline),
    .lsu_address(lsu_imm_address),
    .lsu_bytes_copied(lsu_bytes_copied),
    .lsu_write_op(lsu_write_op),
    .lsu_sign_extension(lsu_sign_extension),
    .mux_lsu_write_data(mux_lsu_write_data),
    .lsu_start_transaction(lsu_start_transaction),
    .mux_lsu_use_addr_adder(mux_lsu_use_addr_adder)
);

Multiplexor #(.ADDR_WIDTH(XLEN), .DATA_WIDTH(XLEN), .SUBORDINATE_NB(1)) instr_multiplexor (
    .clk(clk),
    .rst(rst),
    .bus(i_bus_mult)
);

endmodule