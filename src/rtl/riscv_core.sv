module riscv_core #(
    parameter integer XLEN = 32,
    parameter integer ADDR_WIDTH=32,
    parameter integer LOG2_XLEN = 5
) (
    input   logic               clk,
    input   logic               rst,
    input   logic[XLEN-1:0]     new_pc_addr,
    input   logic               load_pc,
    ahb_if_subordinate.slave    i_bus,
    ahb_if_manager.master       d_bus
);

// Instruction fetch
logic[XLEN-1:0] PC;     // TODO add the pc register in instruction fetch
logic[XLEN-1:0] instr;
logic change_pc;
logic[XLEN-1:0] new_pc_value;
ahb_if_manager #(.ADDR_WIDTH(XLEN), .DATA_WIDTH(XLEN)) i_bus_man ();

// Decoder  
logic [LOG2_XLEN-1:0]   bank_rd_reg1_index;
logic [LOG2_XLEN-1:0]   bank_rd_reg2_index;
logic [LOG2_XLEN-1:0]   bank_wr_reg_index;
logic                   bank_wr_en;
logic [1:0]             mux_bank_wr_reg_word;
logic[XLEN-1:0]         alu_word_in_a;
logic[XLEN-1:0]         alu_word_in_b;
OPCODE_ALU              alu_operation;
logic                   mux_alu_word_in_a;
logic                   mux_alu_word_in_b;
logic                   instr_fetch_change_pc;
logic[XLEN-1:0]         instr_fetch_new_pc_value;
logic                   instr_fetch_halt_instr_fetch;
logic[ADDR_WIDTH-1:0]   lsu_imm_address;


// ALU
logic[XLEN-1:0] alu_word_output;
logic[XLEN-1:0] word_in_a;
logic[XLEN-1:0] word_in_b;

// Bank register
logic[XLEN-1:0]         bank_rd_reg1_word;
logic[XLEN-1:0]         bank_rd_reg2_word;
logic[XLEN-1:0]         bank_wr_reg_word;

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


// Load Store Unit
// ahb_if_manager #(.ADDR_WIDTH(XLEN), .DATA_WIDTH(XLEN)) d_bus_man ();

// Instruction Multiplexor
ahb_if_multiplexor #(.ADDR_WIDTH(XLEN), .DATA_WIDTH(XLEN), .SUBORDINATE_NB(1)) i_bus_mult ();

// Data Multiplexor 
// ahb_if_multiplexor #(.ADDR_WIDTH(XLEN), .DATA_WIDTH(XLEN), .SUBORDINATE_NB(1)) d_bus_mult ();

// Instruction Bus assignement
assign i_bus_mult.hsel = 1'b1;
assign i_bus_mult.hrdata_sub[0] = i_bus.hrdata;
assign i_bus_mult.hresp_sub[0] = i_bus.hresp;
assign i_bus_mult.hreadyout[0] = i_bus.hreadyout;
// assign i_bus_mult.htrans = i_bus_man.htrans;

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

// // Data Bus assignement
// assign d_bus_mult.hsel = 1'b1;
// assign d_bus_mult.hrdata_sub[0] = d_bus.hrdata;
// assign d_bus_mult.hresp_sub[0] = d_bus.hresp;
// assign d_bus_mult.hreadyout[0] = d_bus.hreadyout;
// // assign d_bus_mult.htrans = d_bus_man.htrans;

// assign d_bus.haddr = d_bus_man.haddr;
// assign d_bus.hsize = d_bus_man.hsize;
// assign d_bus.hwdata = d_bus_man.hwdata;
// assign d_bus.hwstrb = d_bus_man.hwstrb;
// assign d_bus.htrans = d_bus_man.htrans;
// assign d_bus.hwrite = d_bus_man.hwrite;
// assign d_bus.hready = d_bus_mult.hready;

// assign d_bus_man.hrdata = d_bus_mult.hrdata;
// assign d_bus_man.hready = d_bus_mult.hready;
// assign d_bus_man.hresp = d_bus_mult.hresp;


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
        2: bank_wr_reg_word = lsu_read_data;
        default: bank_wr_reg_word = '0;
    endcase
end

// LSU address calculation
always_comb begin
    if (mux_lsu_use_addr_adder)
        lsu_address = lsu_imm_address + bank_rd_reg1_word;
    else
        lsu_address = '0;
end

// LSU Write data selection
always_comb begin
    if (mux_lsu_write_data)
        lsu_write_data = bank_rd_reg2_word;
    else
        lsu_write_data = '0;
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
    .clk(clk),
    .rst(rst),
    .word_in_a(word_in_a),
    .word_in_b(word_in_b),
    .operation(alu_operation),
    .word_output(alu_word_output)
);

LSU lsu (
    .clk(clk),
    .rst(rst),
    .address(lsu_address),
    .bytes_copied(lsu_bytes_copied),
    .write_op(lsu_write_op),    // 1 for write, 0 for read
    .sign_extension(lsu_sign_extension), // 1 for signed, 0 for unsigned
    .write_data(lsu_write_data),
    .start_transaction(lsu_start_transaction),
    .read_data(lsu_read_data),
    .load_store_done(),
    .load_store_started(),
    .misaligned_access_execption(),
    .bus(d_bus)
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
    .instr_fetch_halt_instr_fetch(instr_fetch_halt_instr_fetch),
    .lsu_address(lsu_imm_address),
    .lsu_bytes_copied(lsu_bytes_copied),
    .lsu_write_op(lsu_write_op),    // 1 for write, 0 for read
    .lsu_sign_extension(lsu_sign_extension), // 1 for signed, 0 for unsigned
    .mux_lsu_write_data(mux_lsu_write_data),
    .lsu_start_transaction(lsu_start_transaction),
    .mux_lsu_use_addr_adder(mux_lsu_use_addr_adder)
);

Multiplexor #(.ADDR_WIDTH(XLEN), .DATA_WIDTH(XLEN), .SUBORDINATE_NB(1)) instr_multiplexor (
    .clk(clk),
    .rst(rst),
    .bus(i_bus_mult)
);

// Multiplexor #(.ADDR_WIDTH(XLEN), .DATA_WIDTH(XLEN), .SUBORDINATE_NB(1)) data_multiplexor (
//     .clk(clk),
//     .rst(rst),
//     .bus(d_bus_mult)
// );

endmodule