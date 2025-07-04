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
    input   logic[ADDR_WIDTH-1:0]   instr_pc,

    // Bank Register signals
    output  logic [LOG2_XLEN-1:0]   bank_rd_reg1_index,
    output  logic [LOG2_XLEN-1:0]   bank_rd_reg2_index,
    output  logic [LOG2_XLEN-1:0]   bank_wr_reg_index,
    output  logic                   bank_wr_en,
    output  logic[XLEN-1:0]         bank_wr_value,
    output  MUX_BANK_TYPE           mux_bank_wr_reg_word,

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
    output  logic                   is_pc_add_reg,
    output  logic[ADDR_WIDTH-1:0]   pc_add_immediate,
    output  logic[ADDR_WIDTH-1:0]   pc_add_instr_addr,
    output  logic                   jump_instruction, // Indicate that the instruction is a jump instruction
    output  logic                   branch_instruction, // Indicate that the instruction is a branch instruction
    output  logic                   stall_pipeline, // Stall the pipeline if the instruction is not ready to be executed
    output  logic                   jump_ignore_instruction, // Indicate that the instruction should be ignored due to the jump being performed
    input   logic                   branch_flush_pipeline, // Indicate that the branch is taken and the pipeline needs to be flushed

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
MUX_ALU_TYPE            mux_alu_word_in_a_nxt,     mux_alu_word_in_a_ff;
MUX_ALU_TYPE            mux_alu_word_in_b_nxt,     mux_alu_word_in_b_ff;
OPCODE_ALU              alu_operation_nxt,         alu_operation_ff;
logic [XLEN-1:0]        alu_word_in_a_nxt,         alu_word_in_a_ff;
logic [XLEN-1:0]        alu_word_in_b_nxt,         alu_word_in_b_ff;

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

// Stall/Forward signals
logic [LOG2_XLEN-1:0] previous_rd[1:0];

// Jump/Branch logic
logic jump_instruction_nxt, jump_instruction_ff;
logic branch_instruction_nxt, branch_instruction_ff;
logic is_pc_add_reg_nxt, is_pc_add_reg_ff;
logic[ADDR_WIDTH-1:0] pc_add_immediate_nxt, pc_add_immediate_ff;
logic jump_ignore_instruction_nxt, jump_ignore_instruction_ff1, jump_ignore_instruction_ff2;

// Bank register
assign bank_wr_reg_index = bank_wr_reg_index_ff2;
assign bank_wr_value = bank_wr_value_ff2;
assign bank_wr_en = bank_wr_en_ff2;
assign mux_bank_wr_reg_word = mux_bank_wr_reg_word_ff2;
assign alu_operation = alu_operation_ff;
assign mux_alu_word_in_a = mux_alu_word_in_a_ff;
assign mux_alu_word_in_b = mux_alu_word_in_b_ff;
assign alu_word_in_a = alu_word_in_a_ff;
assign alu_word_in_b = alu_word_in_b_ff;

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

// Jump/Branch logic
assign jump_instruction = jump_instruction_ff;
assign branch_instruction = branch_instruction_ff;
assign is_pc_add_reg = is_pc_add_reg_ff;
assign pc_add_immediate = pc_add_immediate_ff;
assign jump_ignore_instruction = jump_ignore_instruction_ff2;
assign jump_ignore_instruction_nxt = jump_instruction_nxt;

always_ff @( posedge clk, rst ) begin
    if (rst) begin
        bank_wr_reg_index_ff1 <= 0;
        bank_wr_reg_index_ff2 <= 0;
        bank_wr_value_ff1 <= 0;
        bank_wr_value_ff2 <= 0;
        bank_wr_en_ff1 <= 0;
        bank_wr_en_ff2 <= 0;
        mux_bank_wr_reg_word_ff1 <= DECODER_VAL;
        mux_bank_wr_reg_word_ff2 <= DECODER_VAL;
        alu_word_in_a_ff <= 0;
        alu_word_in_b_ff <= 0;
        alu_operation_ff <= ADD;
        mux_alu_word_in_a_ff <= IMM_VAL;
        mux_alu_word_in_b_ff <= IMM_VAL;
        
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

        // Stall/Forward signals
        previous_rd[0] <= 0;
        previous_rd[1] <= 0;
        
        // Jump/Branch logic
        jump_instruction_ff <= '0;
        branch_instruction_ff <= '0;
        is_pc_add_reg_ff <= '0;
        pc_add_immediate_ff <= '0;
        pc_add_instr_addr <= '0;
        jump_ignore_instruction_ff1 <= '0;
        jump_ignore_instruction_ff2 <= '0;
    end
    else begin
        bank_wr_reg_index_ff1 <= bank_wr_reg_index_nxt;
        bank_wr_reg_index_ff2 <= bank_wr_reg_index_ff1;
        bank_wr_value_ff1 <= bank_wr_value_nxt;
        bank_wr_value_ff2 <= bank_wr_value_ff1;
        bank_wr_en_ff1 <= bank_wr_en_nxt;
        bank_wr_en_ff2 <= branch_flush_pipeline ? '0 : bank_wr_en_ff1;
        mux_bank_wr_reg_word_ff1 <= mux_bank_wr_reg_word_nxt;
        mux_bank_wr_reg_word_ff2 <= mux_bank_wr_reg_word_ff1;
        alu_word_in_a_ff <= alu_word_in_a_nxt;
        alu_word_in_b_ff <= alu_word_in_b_nxt;
        alu_operation_ff <= alu_operation_nxt;
        mux_alu_word_in_a_ff <= mux_alu_word_in_a_nxt;
        mux_alu_word_in_b_ff <= mux_alu_word_in_b_nxt;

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

        // Stall/Forward signals
        previous_rd[1] <= previous_rd[0];
        previous_rd[0] <= stall_pipeline ? 0 : rd;
        
        // Jump/Branch logic
        jump_instruction_ff <= jump_instruction_nxt;
        branch_instruction_ff <= branch_instruction_nxt;
        is_pc_add_reg_ff <= is_pc_add_reg_nxt;
        pc_add_immediate_ff <= pc_add_immediate_nxt;
        pc_add_instr_addr <= instr_pc;
        jump_ignore_instruction_ff1 <= jump_ignore_instruction_nxt;
        jump_ignore_instruction_ff2 <=jump_ignore_instruction_nxt ? '1 : jump_ignore_instruction_ff1;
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

//Stall the pipeling if input register are dependents of the result of the previous instruction
assign stall_pipeline = (previous_rd[0] != 0) && ((previous_rd[0] == rs1) || (previous_rd[0] == rs2)) ||
                        (previous_rd[1] != 0) && ((previous_rd[1] == rs1) || (previous_rd[1] == rs2));

always_comb begin : instr_decode
    logic error_instruction_decoding; // Use to see if the instruction was correctly decoded in this block
    logic [XLEN-1:0] alu_word_in_b_temp;
    logic auipc;
    OPCODE_CLU branch_op;
    error_instruction_decoding = '0;

    alu_operation_nxt = NOP;   // Just to have less chance to produce something else than 0
    alu_word_in_a_nxt = '0;
    alu_word_in_b_nxt = '0;
    mux_alu_word_in_a_nxt = IMM_VAL;
    mux_alu_word_in_b_nxt = IMM_VAL;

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
    jump_instruction_nxt = '0;
    branch_instruction_nxt = '0;
    is_pc_add_reg_nxt = '0;
    pc_add_immediate_nxt = {{20{imm12[11]}}, imm12};

    // Branch operation
    branch_op = NOCMP;

    if (!stall_pipeline) begin 

        case ({opcode, funct3, funct7}) 
            {7'b0110111,3'b000, 7'd0}: begin    // LUI
                bank_wr_value_nxt = imm32;
                mux_bank_wr_reg_word_nxt = DECODER_VAL;
                bank_wr_reg_index_nxt = rd;
                bank_wr_en_nxt = '1;
            end
            {7'b0010111,3'b000, 7'd0}: begin    // AUIPC
                alu_operation_nxt = ADD;
                alu_word_in_a_nxt = instr_pc;
                mux_alu_word_in_a_nxt = IMM_VAL;
                alu_word_in_b_nxt = imm32;
                mux_alu_word_in_b_nxt = IMM_VAL;
                mux_bank_wr_reg_word_nxt = ALU_VAL;
                bank_wr_reg_index_nxt = rd;
                bank_wr_en_nxt = '1;
                auipc = '1;
            end
            {7'b1101111,3'b000, 7'd0}: begin    // JAL
                pc_add_immediate_nxt = {{11{imm21[20]}}, imm21};
                alu_word_in_a_nxt = instr_pc;
                mux_alu_word_in_a_nxt = IMM_VAL;
                jump_instruction_nxt = '1;
            end
            {7'b1100111,3'b000, 7'd0}: begin    // JALR
                mux_alu_word_in_a_nxt = REG_VAL;
                bank_rd_reg1_index = rs1;
                jump_instruction_nxt = '1;
                is_pc_add_reg_nxt = '1;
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
                alu_operation_nxt = ADD;
            end
            {7'b0110011, 3'b000, 7'b0100000}: begin    // SUB
                alu_operation_nxt = SUB;            
            end
            {7'b0110011, 3'b001, 7'd0}: begin    // SLL
                alu_operation_nxt = SLL;
            end
            {7'b0110011, 3'b010, 7'd0}: begin    // SLT
                clu_operation_nxt = SLT;
            end
            {7'b0110011, 3'b011, 7'd0}: begin    // SLTU
                clu_operation_nxt = SLTU;
            end
            {7'b0110011, 3'b100, 7'd0}: begin    // XOR
                alu_operation_nxt = XOR;
            end
            {7'b0110011, 3'b101, 7'd0}: begin    // SRL
                alu_operation_nxt = SRL;
            end
            {7'b0110011, 3'b101, 7'b0100000}: begin    // SRA
                alu_operation_nxt = SRA;
            end
            {7'b0110011, 3'b110, 7'd0}: begin    // OR
                alu_operation_nxt = OR;
            end
            {7'b0110011, 3'b111, 7'd0}: begin    // AND
                alu_operation_nxt = AND;
            end
            {7'b0010011, 3'b000, 7'd0}: begin    // ADDI
                alu_operation_nxt = ADD;
            end
            {7'b0010011, 3'b010, 7'd0}: begin    // SLTI
                clu_operation_nxt = SLT;
            end
            {7'b0010011, 3'b011, 7'd0}: begin    // SLTIU
                clu_operation_nxt = SLTU;
            end
            {7'b0010011, 3'b100, 7'd0}: begin    // XORI
                alu_operation_nxt = XOR;
            end
            {7'b0010011, 3'b110, 7'd0}: begin    // ORI
                alu_operation_nxt = OR;
            end
            {7'b0010011, 3'b111, 7'd0}: begin    // ANDI
                alu_operation_nxt = AND;
            end
            {7'b0010011, 3'b001, 7'd0}: begin    // SLLI
                alu_operation_nxt = SLL;
                alu_word_in_b_temp[4:0] = shamt;
            end
            {7'b0010011, 3'b101, 7'd0}: begin    // SRLI
                alu_operation_nxt = SRL;
                alu_word_in_b_temp[4:0] = shamt;
            end
            {7'b0010011, 3'b101, 7'b0100000}: begin    // SRAI
                alu_operation_nxt = SRA;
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
            {7'b0100011, 3'b001, 7'd0}: begin   // SH
                lsu_write_op_nxt = '1;
                lsu_sign_extension_nxt = '1;
                lsu_start_transaction_nxt = '1;
                lsu_bytes_copied_nxt = 2'b01;
            end
            {7'b0100011, 3'b000, 7'd0}: begin   // SB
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
            if (!auipc && (alu_operation_nxt != NOP || clu_operation_nxt != NOCMP)) begin
                bank_rd_reg1_index = rs1;
                bank_rd_reg2_index = (instr_type == R) ? rs2 : '0;
                bank_wr_reg_index_nxt = rd;
                mux_bank_wr_reg_word_nxt = (alu_operation_nxt != NOP) ? ALU_VAL : CLU_VAL;
                mux_alu_word_in_a_nxt = (alu_operation_nxt != NOP) ? REG_VAL : IMM_VAL;
                mux_alu_word_in_b_nxt = ((alu_operation_nxt != NOP) && (instr_type == R)) ? REG_VAL : IMM_VAL;
                alu_word_in_b_nxt = (alu_operation_nxt != NOP) ? alu_word_in_b_temp : '0;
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
            if (jump_instruction_nxt) begin
                mux_bank_wr_reg_word_nxt = ALU_VAL;
                bank_wr_reg_index_nxt = rd;

                alu_operation_nxt = ADD;
                alu_word_in_a_nxt = instr_pc;
                alu_word_in_b_nxt = 32'h4;
                mux_alu_word_in_a_nxt = IMM_VAL;
                mux_alu_word_in_b_nxt = IMM_VAL;
            end
            if (branch_op != NOCMP) begin
                branch_instruction_nxt = '1;
                pc_add_immediate_nxt = {{19{imm13[12]}}, imm13};

                clu_operation_nxt = branch_op;
                bank_rd_reg1_index = rs1;
                bank_rd_reg2_index = rs2;
                mux_clu_word_in_a_nxt = REG_VAL;
                mux_clu_word_in_b_nxt = REG_VAL;            
            end
        end
    end
end

endmodule