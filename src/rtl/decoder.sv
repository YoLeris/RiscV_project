// Decoder that will control the rest of the block
// Decode supported instruction, do nothing if instruction is not implemented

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
    output  logic[XLEN-1:0]         bank_wr_value,
    output  MUX_BANK_TYPE           mux_bank_wr_reg_word,
    output  MUX_PC                  mux_pc,

    // ALU signals
    output  logic[XLEN-1:0] alu_word_in_a,
    output  logic[XLEN-1:0] alu_word_in_b,
    output  OPCODE_ALU      alu_operation,
    output  MUX_ALU_TYPE    mux_alu_word_in_a,  // 1 for reg value, 0 for decoder value
    output  MUX_ALU_TYPE    mux_alu_word_in_b,  // 1 for reg value, 0 for decoder value

    // CLU signals
    output  logic[XLEN-1:0] clu_word_in_a,
    output  logic[XLEN-1:0] clu_word_in_b,
    output  OPCODE_CLU      clu_operation,
    output  MUX_ALU_TYPE    mux_clu_word_in_a,
    output  MUX_ALU_TYPE    mux_clu_word_in_b,
    output  logic           invert_clu_result,

    // Jump Instruction signals
    output  logic           halt_instr_fetch,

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
logic[XLEN-1:0]         bank_wr_value_nxt,          bank_wr_value_ff1,          bank_wr_value_ff2;
logic                   bank_wr_en_nxt,             bank_wr_en_ff1,             bank_wr_en_ff2;
MUX_BANK_TYPE           mux_bank_wr_reg_word_nxt,   mux_bank_wr_reg_word_ff1,   mux_bank_wr_reg_word_ff2;
MUX_ALU_TYPE            mux_alu_word_in_a_nxt1,     mux_alu_word_in_a_ff1,      mux_alu_word_in_a_ff2,      mux_alu_word_in_a_nxt2;
MUX_ALU_TYPE            mux_alu_word_in_b_nxt1,     mux_alu_word_in_b_ff1,      mux_alu_word_in_b_ff2,      mux_alu_word_in_b_nxt2;
OPCODE_ALU              alu_operation_nxt1,         alu_operation_ff1,          alu_operation_ff2,          alu_operation_nxt2;
logic [XLEN-1:0]        alu_word_in_a_nxt1,         alu_word_in_a_ff1,          alu_word_in_a_ff2,          alu_word_in_a_nxt2;
logic [XLEN-1:0]        alu_word_in_b_nxt1,         alu_word_in_b_ff1,          alu_word_in_b_ff2,          alu_word_in_b_nxt2;
logic                   jump_second_cycle_nxt,      jump_second_cycle_ff;

MUX_PC      mux_pc_nxt,  mux_pc_ff;

// CLU logic
OPCODE_CLU              clu_operation_nxt,         clu_operation_ff;
logic [XLEN-1:0]        clu_word_in_a_nxt,         clu_word_in_a_ff;
logic [XLEN-1:0]        clu_word_in_b_nxt,         clu_word_in_b_ff;
MUX_ALU_TYPE            mux_clu_word_in_a_nxt,     mux_clu_word_in_a_ff;
MUX_ALU_TYPE            mux_clu_word_in_b_nxt,     mux_clu_word_in_b_ff;
logic                   invert_clu_result_nxt,     invert_clu_result_ff;

// LSU logic
logic[ADDR_WIDTH-1:0]       lsu_address_nxt,            lsu_address_ff;
logic[$clog2(XLEN/8)-1:0]   lsu_bytes_copied_nxt,       lsu_bytes_copied_ff;
logic                       lsu_write_op_nxt,           lsu_write_op_ff;
logic                       lsu_sign_extension_nxt,     lsu_sign_extension_ff;
logic                       mux_lsu_write_data_nxt,     mux_lsu_write_data_ff;
logic                       lsu_start_transaction_nxt,  lsu_start_transaction_ff;
logic                       mux_lsu_use_addr_adder_nxt, mux_lsu_use_addr_adder_ff;

assign mux_pc = mux_pc_ff;

// Bank register
assign bank_wr_reg_index = bank_wr_reg_index_ff2;
assign bank_wr_value = bank_wr_value_ff2;
assign bank_wr_en = bank_wr_en_ff2;
assign mux_bank_wr_reg_word = mux_bank_wr_reg_word_ff2;
assign alu_operation = alu_operation_ff1;
assign mux_alu_word_in_a = mux_alu_word_in_a_ff1;
assign mux_alu_word_in_b = mux_alu_word_in_b_ff1;
assign alu_word_in_a = alu_word_in_a_ff1;
assign alu_word_in_b = alu_word_in_b_ff1;

// CLU 
assign clu_operation = clu_operation_ff;
assign clu_word_in_a = clu_word_in_a_ff;
assign clu_word_in_b = clu_word_in_b_ff;
assign mux_clu_word_in_a = mux_clu_word_in_a_ff;
assign mux_clu_word_in_b = mux_clu_word_in_b_ff;
assign invert_clu_result = invert_clu_result_ff;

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
        mux_pc_ff <= NORMAL;
        bank_wr_reg_index_ff1 <= 0;
        bank_wr_reg_index_ff2 <= 0;
        bank_wr_value_ff1 <= 0;
        bank_wr_value_ff2 <= 0;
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

        // CLU
        clu_operation_ff <= NOCMP;
        clu_word_in_a_ff <= '0;
        clu_word_in_b_ff <= '0;
        mux_clu_word_in_a_ff <= IMM_VAL;
        mux_clu_word_in_b_ff <= IMM_VAL;
        invert_clu_result_ff <= '0;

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
    end
    else begin
        mux_pc_ff <= mux_pc_nxt;
        bank_wr_reg_index_ff1 <= bank_wr_reg_index_nxt;
        bank_wr_reg_index_ff2 <= bank_wr_reg_index_ff1;
        bank_wr_value_ff1 <= bank_wr_value_nxt;
        bank_wr_value_ff2 <= bank_wr_value_ff1;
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

        // CLU
        clu_operation_ff <= clu_operation_nxt;
        clu_word_in_a_ff <= clu_word_in_a_nxt;
        clu_word_in_b_ff <= clu_word_in_b_nxt;
        mux_clu_word_in_a_ff <= mux_clu_word_in_a_nxt;
        mux_clu_word_in_b_ff <= mux_clu_word_in_b_nxt;
        invert_clu_result_ff <= invert_clu_result_nxt;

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
    end
end

logic [6:0] opcode, funct7;
logic [2:0] funct3;
logic [LOG2_XLEN-1:0] rd, rs1, rs2, shamt;
logic [11:0] imm12;
logic [12:0] imm13;
logic [20:0] imm21;
logic [31:0] imm32;

always_comb begin : instr_type_decode
    opcode = instruction[6:0];
    instr_type = NONE;
    unique case (opcode)
        7'b0110111: instr_type = U; // LUI instruction
        7'b0010111: instr_type = U; // AUIPC instruction
        7'b0110011: instr_type = R;
        7'b0010011: instr_type = (instruction[13:12] == 2'b01) ? I_SHIFT : I; 
        7'b0000011: instr_type = I; // Load instruction
        7'b0100011: instr_type = S; // Store instruction
        7'b1101111: instr_type = J; // JAL instruction
        7'b1100111: instr_type = I; // JALR instruction
        7'b1100011: instr_type = B; // BRANCH instruction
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
    imm13 = '0;
    imm21 = '0;
    imm32 = '0;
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
        U: begin
            rd = instruction[11:7];
            imm32[31:12] = instruction[31:12];
        end
        J: begin
            rd = instruction[11:7];
            imm21[10:1] = instruction[30:21];
            imm21[11] = instruction[20];
            imm21[19:12] = instruction[19:12];
            imm21[20] = instruction[31];
        end
        B: begin
            funct3 = instruction[14:12];
            rs1 = instruction[19:15];
            rs2 = instruction[24:20];
            imm13[4:1] = instruction[11:8];
            imm13[10:5] = instruction[30:25];
            imm13[11] = instruction[7];
            imm13[12]= instruction[31];
        end
    endcase
end

always_comb begin : instr_decode
    logic error_instruction_decoding; // Use to see if the instruction was correctly decoded in this block
    logic [XLEN-1:0] alu_word_in_b_temp;
    logic jump_op;
    logic auipc;
    OPCODE_CLU branch_op;
    error_instruction_decoding = '0;

    mux_pc_nxt = NORMAL;
    halt_instr_fetch = '0;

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
    bank_wr_value_nxt = '0;
    bank_wr_en_nxt = '0;
    alu_word_in_b_temp = {{20{imm12[11]}}, imm12};
    mux_bank_wr_reg_word_nxt = DECODER_VAL;

    auipc = '0;
    
    // CLU
    clu_operation_nxt = NOCMP;
    clu_word_in_a_nxt = '0;
    clu_word_in_b_nxt = '0;
    mux_clu_word_in_a_nxt = IMM_VAL;
    mux_clu_word_in_b_nxt = IMM_VAL;
    invert_clu_result_nxt = '0;

    // LSU
    lsu_address_nxt           = '0;
    lsu_bytes_copied_nxt      = '0;
    lsu_write_op_nxt          = '0;
    lsu_sign_extension_nxt    = '0;
    mux_lsu_write_data_nxt    = '0;
    lsu_start_transaction_nxt = '0;
    mux_lsu_use_addr_adder_nxt= '0;

    // Jump operation
    jump_op = '0;
    jump_second_cycle_nxt = '0;

    // Branch operation
    branch_op = NOCMP;

    case ({opcode, funct3, funct7}) 
        {7'b0110111,3'b000, 7'd0}: begin    // LUI
            bank_wr_value_nxt = imm32;
            mux_bank_wr_reg_word_nxt = DECODER_VAL;
            bank_wr_reg_index_nxt = rd;
            bank_wr_en_nxt = '1;
        end
        {7'b0010111,3'b000, 7'd0}: begin    // AUIPC
            alu_operation_nxt1 = ADD;
            alu_word_in_a_nxt1 = instr_pc;
            mux_alu_word_in_a_nxt1 = IMM_VAL;
            alu_word_in_b_nxt1 = imm32;
            mux_alu_word_in_b_nxt1 = IMM_VAL;
            mux_bank_wr_reg_word_nxt = ALU_VAL;
            bank_wr_reg_index_nxt = rd;
            bank_wr_en_nxt = '1;
            auipc = '1;
        end
        {7'b1101111,3'b000, 7'd0}: begin    // JAL
            jump_op = '1;
            alu_word_in_b_temp = {{11{imm21[20]}}, imm21};
            alu_word_in_a_nxt1 = instr_pc;
            mux_alu_word_in_a_nxt1 = IMM_VAL;
        end
        {7'b1100111,3'b000, 7'd0}: begin    // JALR
            jump_op = '1;
            mux_alu_word_in_a_nxt1 = REG_VAL;
            bank_rd_reg1_index = rs1;
        end
        {7'b1100011,3'b000, 7'd0}: begin    // BEQ
            branch_op = EQ;
        end
        {7'b1100011,3'b001, 7'd0}: begin    // BNE
            branch_op = EQ;
            invert_clu_result_nxt = '1;
        end
        {7'b1100011,3'b100, 7'd0}: begin    // BLT
            branch_op = SLT;
        end
        {7'b1100011,3'b110, 7'd0}: begin    // BLTU
            branch_op = SLTU;
        end
        {7'b1100011,3'b101, 7'd0}: begin    // BGE
            branch_op = GE;
        end
        {7'b1100011,3'b111, 7'd0}: begin    // BGEU
            branch_op = GEU;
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
        {7'b0110011, 3'b010, 7'd0}: begin    // SLT
            clu_operation_nxt = SLT;
        end
        {7'b0110011, 3'b011, 7'd0}: begin    // SLTU
            clu_operation_nxt = SLTU;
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
        {7'b0010011, 3'b010, 7'd0}: begin    // SLTI
            clu_operation_nxt = SLT;
        end
        {7'b0010011, 3'b011, 7'd0}: begin    // SLTIU
            clu_operation_nxt = SLTU;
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
        default: begin
            error_instruction_decoding = '1;
        end 
    endcase

    if (!error_instruction_decoding) begin
        bank_wr_en_nxt = '1;
        if (!auipc && (alu_operation_nxt1 != NOP || clu_operation_nxt != NOCMP)) begin
            bank_rd_reg1_index = rs1;
            bank_rd_reg2_index = (instr_type == R) ? rs2 : '0;
            bank_wr_reg_index_nxt = rd;
            mux_bank_wr_reg_word_nxt = (alu_operation_nxt1 != NOP) ? ALU_VAL : CLU_VAL;
            mux_alu_word_in_a_nxt1 = (alu_operation_nxt1 != NOP) ? REG_VAL : IMM_VAL;
            mux_alu_word_in_b_nxt1 = ((alu_operation_nxt1 != NOP) && (instr_type == R)) ? REG_VAL : IMM_VAL;
            alu_word_in_b_nxt1 = (alu_operation_nxt1 != NOP) ? alu_word_in_b_temp : '0;
            mux_clu_word_in_a_nxt = (clu_operation_nxt != NOCMP) ? REG_VAL : IMM_VAL;
            mux_clu_word_in_b_nxt = ((clu_operation_nxt != NOCMP) && (instr_type == R)) ? REG_VAL : IMM_VAL;
            clu_word_in_b_nxt = (clu_operation_nxt != NOCMP) ? alu_word_in_b_temp : '0;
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
        if (jump_op) begin
            mux_alu_word_in_b_nxt1 = IMM_VAL;
            mux_bank_wr_reg_word_nxt = EARLY_ALU_VAL;
            bank_wr_reg_index_nxt = rd;
            alu_word_in_b_nxt1 = alu_word_in_b_temp;
            alu_operation_nxt1 = ADD;
            mux_pc_nxt = JUMP;
            jump_second_cycle_nxt = '1;
            alu_operation_nxt2 = ADD;
            alu_word_in_a_nxt2 = instr_pc;
            alu_word_in_b_nxt2 = 32'h4;
            mux_alu_word_in_a_nxt2 = IMM_VAL;
            mux_alu_word_in_b_nxt2 = IMM_VAL;
            halt_instr_fetch = '1;
        end
        if (branch_op != NOCMP) begin
            mux_pc_nxt = BRANCH;
            halt_instr_fetch = '1;
            alu_operation_nxt1 = ADD;
            alu_word_in_a_nxt1 = instr_pc;
            alu_word_in_b_nxt1 = {{19{imm13[12]}}, imm13};

            clu_operation_nxt = branch_op;
            bank_rd_reg1_index = rs1;
            bank_rd_reg2_index = rs2;
            mux_clu_word_in_a_nxt = REG_VAL;
            mux_clu_word_in_b_nxt = REG_VAL;            
        end
    end
end

endmodule