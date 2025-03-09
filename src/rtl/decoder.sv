module riscv_decoder #(
    parameter integer XLEN = 32,
    parameter integer ADDR_WIDTH=32,
    parameter integer LOG2_XLEN = 5
) (
    input   logic                   clk,
    input   logic                   rst,
    input   logic[XLEN-1:0]         instruction,
    input   logic                   instr_valid,
    input   logic[ADDR_WIDTH-1:0]   instr_pc,

    // Bank Register signals
    output  logic [LOG2_XLEN-1:0]   bank_rd_reg1_index,
    output  logic [LOG2_XLEN-1:0]   bank_rd_reg2_index,
    output  logic [LOG2_XLEN-1:0]   bank_wr_reg_index,
    output  logic                   bank_wr_en,
    output  logic[XLEN-1:0]         bank_write_value,
    output  MUX_BANK_TYPE           mux_bank_wr_reg_word,
    output  logic                   new_pc,
    output  logic                   pc_increment,
    output  MUX_PC_INCR_TYPE        mux_pc_increment,

    // ALU signals
    output  logic[XLEN-1:0] alu_word_in_a,
    output  logic[XLEN-1:0] alu_word_in_b,
    output  OPCODE_ALU      alu_operation,
    output  MUX_ALU_TYPE    mux_alu_word_in_a,  // 1 for reg value, 0 for decoder value
    output  MUX_ALU_TYPE    mux_alu_word_in_b,  // 1 for reg value, 0 for decoder value

    // Jump Instruction signals
    output  logic           halt_instr_fetch,
    output  logic           mux_jump_new_pc,

    // LSU
    output  logic[ADDR_WIDTH-1:0]       lsu_address,
    output  logic[$clog2(XLEN/8)-1:0]   lsu_bytes_copied,
    output  logic                       lsu_write_op,
    output  logic                       lsu_sign_extension,
    output  logic                       lsu_start_transaction,
    output  logic                       mux_lsu_use_addr_adder,
    output  logic                       mux_lsu_write_data
);

RISCV_INSTR_TYPE instr_type;

logic[LOG2_XLEN-1:0]    bank_wr_reg_index_nxt,      bank_wr_reg_index_ff1,      bank_wr_reg_index_ff2;
logic                   bank_wr_en_nxt,             bank_wr_en_ff1,             bank_wr_en_ff2;
MUX_BANK_TYPE           mux_bank_wr_reg_word_nxt,   mux_bank_wr_reg_word_ff1,   mux_bank_wr_reg_word_ff2;
MUX_ALU_TYPE            mux_alu_word_in_a_nxt1,     mux_alu_word_in_a_ff1,      mux_alu_word_in_a_ff2,      mux_alu_word_in_a_nxt2;
MUX_ALU_TYPE            mux_alu_word_in_b_nxt1,     mux_alu_word_in_b_ff1,      mux_alu_word_in_b_ff2,      mux_alu_word_in_b_nxt2;
OPCODE_ALU              alu_operation_nxt1,         alu_operation_ff1,          alu_operation_ff2,          alu_operation_nxt2;
logic [XLEN-1:0]        alu_word_in_a_nxt1,         alu_word_in_a_ff1,          alu_word_in_a_ff2,          alu_word_in_a_nxt2;
logic [XLEN-1:0]        alu_word_in_b_nxt1,         alu_word_in_b_ff1,          alu_word_in_b_ff2,          alu_word_in_b_nxt2;
logic                   jump_second_cycle_nxt,      jump_second_cycle_ff;

logic               new_pc_nxt,            new_pc_ff;
logic               pc_increment_nxt,      pc_increment_ff;
MUX_PC_INCR_TYPE    mux_pc_increment_nxt,  mux_pc_increment_ff;
// logic               halt_instr_fetch_nxt;
logic               mux_jump_new_pc_nxt;

// LSU logic
logic[ADDR_WIDTH-1:0]       lsu_address_nxt,            lsu_address_ff;
logic[$clog2(XLEN/8)-1:0]   lsu_bytes_copied_nxt,       lsu_bytes_copied_ff;
logic                       lsu_write_op_nxt,           lsu_write_op_ff;
logic                       lsu_sign_extension_nxt,     lsu_sign_extension_ff;
logic                       mux_lsu_write_data_nxt,     mux_lsu_write_data_ff;
logic                       lsu_start_transaction_nxt,  lsu_start_transaction_ff;
logic                       mux_lsu_use_addr_adder_nxt, mux_lsu_use_addr_adder_ff;

assign new_pc = new_pc_ff;
assign pc_increment = pc_increment_ff;
assign mux_pc_increment = mux_pc_increment_ff;

// Bank register
assign bank_wr_reg_index = bank_wr_reg_index_ff2;
assign bank_wr_en = bank_wr_en_ff2;
assign mux_bank_wr_reg_word = mux_bank_wr_reg_word_ff2;
assign alu_operation = alu_operation_ff1;
assign mux_alu_word_in_a = mux_alu_word_in_a_ff1;
assign mux_alu_word_in_b = mux_alu_word_in_b_ff1;
assign alu_word_in_a = alu_word_in_a_ff1;
assign alu_word_in_b = alu_word_in_b_ff1;

// LSU
assign lsu_address            = lsu_address_ff;
assign lsu_bytes_copied       = lsu_bytes_copied_ff;
assign lsu_write_op           = lsu_write_op_ff;
assign lsu_sign_extension     = lsu_sign_extension_ff;
assign mux_lsu_write_data     = mux_lsu_write_data_ff;
assign lsu_start_transaction  = lsu_start_transaction_ff;
assign mux_lsu_use_addr_adder = mux_lsu_use_addr_adder_ff;



always_ff @( posedge clk, rst ) begin
    if (rst) begin
        new_pc_ff <= '0;
        pc_increment_ff <= '0;
        mux_pc_increment_ff <= INSTR_FETCH;
        bank_wr_reg_index_ff1 <= 0;
        bank_wr_reg_index_ff2 <= 0;
        bank_wr_en_ff1 <= 0;
        bank_wr_en_ff2 <= 0;
        mux_bank_wr_reg_word_ff1 <= DECODER_VAL;
        mux_bank_wr_reg_word_ff2 <= DECODER_VAL;
        alu_word_in_a_ff1 <= 0;
        alu_word_in_b_ff1 <= 0;
        alu_operation_ff1 <= ADD;
        mux_alu_word_in_a_ff1 <= IMM_VAL;
        mux_alu_word_in_b_ff1 <= IMM_VAL;
        alu_word_in_a_ff2 <= 0;
        alu_word_in_b_ff2 <= 0;
        alu_operation_ff2 <= ADD;
        mux_alu_word_in_a_ff2 <= IMM_VAL;
        mux_alu_word_in_b_ff2 <= IMM_VAL;
        // halt_instr_fetch <= 0;

        // LSU
        lsu_address_ff              <= 0;
        lsu_bytes_copied_ff         <= 0;
        lsu_write_op_ff             <= 0;
        lsu_sign_extension_ff       <= 0;
        mux_lsu_write_data_ff       <= 0;
        lsu_start_transaction_ff    <= 0;
        mux_lsu_use_addr_adder_ff   <= 0;

        // Decoder internal control signal
        jump_second_cycle_ff <= 0;
        mux_jump_new_pc <= '0;
    end
    else begin
        new_pc_ff <= new_pc_nxt;
        pc_increment_ff <= pc_increment_nxt;
        mux_pc_increment_ff <= mux_pc_increment_nxt;
        bank_wr_reg_index_ff1 <= bank_wr_reg_index_nxt;
        bank_wr_reg_index_ff2 <= bank_wr_reg_index_ff1;
        bank_wr_en_ff1 <= bank_wr_en_nxt;
        bank_wr_en_ff2 <= bank_wr_en_ff1;
        mux_bank_wr_reg_word_ff1 <= mux_bank_wr_reg_word_nxt;
        mux_bank_wr_reg_word_ff2 <= mux_bank_wr_reg_word_ff1;
        alu_word_in_a_ff2 <= alu_word_in_a_nxt2;
        alu_word_in_b_ff2 <= alu_word_in_b_nxt2;
        alu_operation_ff2 <= alu_operation_nxt2;
        mux_alu_word_in_a_ff2 <= mux_alu_word_in_a_nxt2;
        mux_alu_word_in_b_ff2 <= mux_alu_word_in_b_nxt2;
        alu_word_in_a_ff1 <= jump_second_cycle_ff ? alu_word_in_a_ff2 : alu_word_in_a_nxt1;
        alu_word_in_b_ff1 <= jump_second_cycle_ff ? alu_word_in_b_ff2 : alu_word_in_b_nxt1;
        alu_operation_ff1 <= jump_second_cycle_ff ? alu_operation_ff2 : alu_operation_nxt1;
        mux_alu_word_in_a_ff1 <= jump_second_cycle_ff ? mux_alu_word_in_a_ff2 : mux_alu_word_in_a_nxt1;
        mux_alu_word_in_b_ff1 <= jump_second_cycle_ff ? mux_alu_word_in_b_ff2 : mux_alu_word_in_b_nxt1;
        // halt_instr_fetch <= halt_instr_fetch_nxt;

        // LSU
        lsu_address_ff           <= lsu_address_nxt;
        lsu_bytes_copied_ff      <= lsu_bytes_copied_nxt;
        lsu_write_op_ff          <= lsu_write_op_nxt;
        lsu_sign_extension_ff    <= lsu_sign_extension_nxt;
        mux_lsu_write_data_ff    <= mux_lsu_write_data_nxt;
        lsu_start_transaction_ff <= lsu_start_transaction_nxt;
        mux_lsu_use_addr_adder_ff<= mux_lsu_use_addr_adder_nxt;

        // Decoder internal control signal
        jump_second_cycle_ff <= jump_second_cycle_nxt;
        mux_jump_new_pc <= mux_jump_new_pc_nxt;
    end
end

logic [6:0] opcode, funct7;
logic [2:0] funct3;
logic [LOG2_XLEN-1:0] rd, rs1, rs2, shamt;
logic [11:0] imm12;
logic [20:0] imm21;

always_comb begin : instr_type_decode
    opcode = instruction[6:0];
    instr_type = NONE;
    unique case (opcode)
        7'b0110011: instr_type = R;
        7'b0010011: instr_type = (instruction[13:12] == 2'b01) ? I_SHIFT : I; 
        7'b0000011: instr_type = I; // Load instruction
        7'b0100011: instr_type = S; // Store instruction
        7'b1101111: instr_type = J; // JAL instruction
        7'b1100111: instr_type = I; // JALR instruction
        default: instr_type = NONE; 
    endcase
end

always_comb begin : instr_param_decode
    rd = '0;
    funct3 = '0;
    rs1 = '0;
    rs2 = '0;
    funct7 = '0; 
    imm12 = '0;
    imm21 = '0;
    shamt = '0;
    case (instr_type)
        R: begin
            rd = instruction[11:7];
            funct3 = instruction[14:12];
            rs1 = instruction[19:15];
            rs2 = instruction[24:20];
            funct7 = instruction[31:25];            
        end 
        I: begin
            rd = instruction[11:7];
            funct3 = instruction[14:12];
            rs1 = instruction[19:15];
            imm12 = instruction[31:20];            
        end
        I_SHIFT: begin
            rd = instruction[11:7];
            funct3 = instruction[14:12];
            rs1 = instruction[19:15];
            shamt = instruction[24:20];
            funct7 = instruction[31:25];
        end
        S: begin
            funct3 = instruction[14:12];
            rs1 = instruction[19:15];
            rs2 = instruction[24:20];
            imm12 = {5'b0, instruction[31:25]} << 5 | {7'b0, instruction[11:7]};            
        end
        J: begin
            rd = instruction[11:7];
            imm21[10:1] = instruction[30:21];
            imm21[11] = instruction[20];
            imm21[19:12] = instruction[19:12];
            imm21[20] = instruction[31];
        end
    endcase
end

always_comb begin : instr_decode
    logic error_instruction_decoding; // Use to see if the instruction was correctly decoded in this block
    logic [XLEN-1:0] alu_word_in_b_temp;
    logic jbu_op;
    error_instruction_decoding = '0;

    mux_pc_increment_nxt = INSTR_FETCH;
    halt_instr_fetch = '0;
    // halt_instr_fetch_nxt = '0;

    alu_operation_nxt1 = NOP;   // Just to have less chance to produce something else than 0
    alu_word_in_a_nxt1 = '0;
    alu_word_in_b_nxt1 = '0;
    mux_alu_word_in_a_nxt1 = IMM_VAL;
    mux_alu_word_in_b_nxt1 = IMM_VAL;
    alu_operation_nxt2 = NOP;   // Just to have less chance to produce something else than 0
    alu_word_in_a_nxt2 = '0;
    alu_word_in_b_nxt2 = '0;
    mux_alu_word_in_a_nxt2 = IMM_VAL;
    mux_alu_word_in_b_nxt2 = IMM_VAL;

    bank_rd_reg1_index = 0;
    bank_rd_reg2_index = 0;
    bank_wr_reg_index_nxt = 0;
    bank_wr_en_nxt = '0;
    alu_word_in_b_temp = {{20{imm12[11]}}, imm12};
    mux_bank_wr_reg_word_nxt = DECODER_VAL;

    // LSU
    lsu_address_nxt           = '0;
    lsu_bytes_copied_nxt      = '0;
    lsu_write_op_nxt          = '0;
    lsu_sign_extension_nxt    = '0;
    mux_lsu_write_data_nxt    = '0;
    lsu_start_transaction_nxt = '0;
    mux_lsu_use_addr_adder_nxt= '0;

    // Jump operation
    jbu_op = '0;
    jump_second_cycle_nxt = '0;
    mux_jump_new_pc_nxt = '0;
    new_pc_nxt = '0;

    case ({opcode, funct3, funct7}) 
        {7'b1101111,3'b000, 7'd0}: begin    // JAL
            jbu_op = '1;
            alu_word_in_b_temp = {{11{imm21[20]}}, imm21};
            alu_word_in_a_nxt1 = instr_pc;
            mux_alu_word_in_a_nxt1 = IMM_VAL;
        end
        {7'b1100111,3'b000, 7'd0}: begin    // JALR
            jbu_op = '1;
            mux_alu_word_in_a_nxt1 = REG_VAL;
            bank_rd_reg1_index = rs1;
        end
        {7'b0110011,3'b000, 7'd0}: begin    // ADD
            alu_operation_nxt1 = ADD;
        end
        {7'b0110011, 3'b000, 7'b0100000}: begin    // SUB
            alu_operation_nxt1 = SUB;            
        end
        {7'b0110011, 3'b001, 7'd0}: begin    // SLL
            alu_operation_nxt1 = SLL;
        end
        {7'b0110011, 3'b100, 7'd0}: begin    // XOR
            alu_operation_nxt1 = XOR;
        end
        {7'b0110011, 3'b101, 7'd0}: begin    // SRL
            alu_operation_nxt1 = SRL;
        end
        {7'b0110011, 3'b101, 7'b0100000}: begin    // SRL
            alu_operation_nxt1 = SRL;
        end
        {7'b0110011, 3'b110, 7'd0}: begin    // OR
            alu_operation_nxt1 = OR;
        end
        {7'b0110011, 3'b111, 7'd0}: begin    // AND
            alu_operation_nxt1 = AND;
        end
        {7'b0010011, 3'b000, 7'd0}: begin    // ADDI
            alu_operation_nxt1 = ADD;
        end
        {7'b0010011, 3'b100, 7'd0}: begin    // XORI
            alu_operation_nxt1 = XOR;
        end
        {7'b0010011, 3'b110, 7'd0}: begin    // ORI
            alu_operation_nxt1 = OR;
        end
        {7'b0010011, 3'b111, 7'd0}: begin    // ANDI
            alu_operation_nxt1 = AND;
        end
        {7'b0010011, 3'b001, 7'd0}: begin    // SLLI
            alu_operation_nxt1 = SLL;
            alu_word_in_b_temp[4:0] = shamt;
        end
        {7'b0010011, 3'b101, 7'd0}: begin    // SRLI
            alu_operation_nxt1 = SRL;
            alu_word_in_b_temp[4:0] = shamt;
        end
        {7'b0010011, 3'b101, 7'b0100000}: begin    // SRAI
            alu_operation_nxt1 = SRA;
            alu_word_in_b_temp[4:0] = shamt;
        end
        {7'b0000011, 3'b000, 7'd0}: begin   // LB
            lsu_write_op_nxt = '0;
            lsu_sign_extension_nxt = '1;
            lsu_start_transaction_nxt = '1;
            lsu_bytes_copied_nxt = 2'b00;
        end
        {7'b0000011, 3'b001, 7'd0}: begin   // LH
            lsu_write_op_nxt = '0;
            lsu_sign_extension_nxt = '1;
            lsu_start_transaction_nxt = '1;
            lsu_bytes_copied_nxt = 2'b01;
        end
        {7'b0000011, 3'b010, 7'd0}: begin   // LW
            lsu_write_op_nxt = '0;
            lsu_sign_extension_nxt = '1;
            lsu_start_transaction_nxt = '1;
            lsu_bytes_copied_nxt = 2'b10;
        end
        {7'b0000011, 3'b100, 7'd0}: begin   // LBU
            lsu_write_op_nxt = '0;
            lsu_sign_extension_nxt = '0;
            lsu_start_transaction_nxt = '1;
            lsu_bytes_copied_nxt = 2'b00;
        end
        {7'b0000011, 3'b101, 7'd0}: begin   // LHU
            lsu_write_op_nxt = '0;
            lsu_sign_extension_nxt = '0;
            lsu_start_transaction_nxt = '1;
            lsu_bytes_copied_nxt = 2'b01;
        end
        default: begin
            error_instruction_decoding = '1;
        end 
        {7'b0100011, 3'b010, 7'd0}: begin   // SW
            lsu_write_op_nxt = '1;
            lsu_sign_extension_nxt = '1;
            lsu_start_transaction_nxt = '1;
            lsu_bytes_copied_nxt = 2'b10;
        end
        {7'b0100011, 3'b101, 7'd0}: begin   // SH
            lsu_write_op_nxt = '1;
            lsu_sign_extension_nxt = '1;
            lsu_start_transaction_nxt = '1;
            lsu_bytes_copied_nxt = 2'b01;
        end
        {7'b0100011, 3'b100, 7'd0}: begin   // SB
            lsu_write_op_nxt = '1;
            lsu_sign_extension_nxt = '1;
            lsu_start_transaction_nxt = '1;
            lsu_bytes_copied_nxt = 2'b00;
        end
    endcase

    if (!error_instruction_decoding) begin
        bank_wr_en_nxt = '1;
        if (alu_operation_nxt1 != NOP) begin
            bank_rd_reg1_index = rs1;
            bank_rd_reg2_index = (instr_type == R) ? rs2 : '0;
            bank_wr_reg_index_nxt = rd;
            mux_bank_wr_reg_word_nxt = ALU_VAL;
            mux_alu_word_in_a_nxt1 = REG_VAL;
            mux_alu_word_in_b_nxt1 = (instr_type == R) ? REG_VAL : IMM_VAL;
            alu_word_in_b_nxt1 = alu_word_in_b_temp;
        end
        if (lsu_start_transaction_nxt) begin
            bank_rd_reg1_index = rs1;
            lsu_address_nxt = {{20{imm12[11]}}, imm12};
            mux_lsu_use_addr_adder_nxt = '1;
            if (lsu_write_op_nxt) begin
                bank_rd_reg2_index = rs2; 
                bank_wr_en_nxt = '0;
                mux_lsu_write_data_nxt = '1;
            end
            else begin
                mux_bank_wr_reg_word_nxt = LSU_VAL;
                bank_wr_reg_index_nxt = rd;                
            end
        end
        if (jbu_op) begin
            mux_alu_word_in_b_nxt1 = IMM_VAL;
            mux_bank_wr_reg_word_nxt = EARLY_ALU_VAL;
            bank_wr_reg_index_nxt = rd;
            alu_word_in_b_nxt1 = alu_word_in_b_temp;
            alu_operation_nxt1 = ADD;
            mux_pc_increment_nxt = DECODER;
            pc_increment_nxt = '1;
            new_pc_nxt = '1;
            jump_second_cycle_nxt = '1;
            alu_operation_nxt2 = ADD;
            alu_word_in_a_nxt2 = instr_pc;
            alu_word_in_b_nxt2 = 32'h4;
            mux_alu_word_in_a_nxt2 = IMM_VAL;
            mux_alu_word_in_b_nxt2 = IMM_VAL;
            halt_instr_fetch = '1;
            // halt_instr_fetch_nxt = '1;
            mux_jump_new_pc_nxt = '1;
            // TODO stop instruction fetch on this cycle
        end
    end
end

endmodule