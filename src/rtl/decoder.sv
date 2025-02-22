

typedef enum { NONE, R, I, I_SHIFT, S, B, U, J } RISCV_INSTR_TYPE;

module riscv_decoder #(
    parameter integer XLEN = 32,
    parameter integer ADDR_WIDTH=32,
    parameter integer LOG2_XLEN = 5
) (
    input   logic           clk,
    input   logic           rst,
    input   logic[XLEN-1:0] instruction,
    input   logic           instr_valid,

    // Bank Register signals
    output  logic [LOG2_XLEN-1:0]   bank_rd_reg1_index,
    output  logic [LOG2_XLEN-1:0]   bank_rd_reg2_index,
    output  logic [LOG2_XLEN-1:0]   bank_wr_reg_index,
    output  logic                   bank_wr_en,
    output  logic [1:0]             mux_bank_wr_reg_word,   // 1 for alu results, 2 for lsu

    // ALU signals
    output  logic[XLEN-1:0] alu_word_in_a,
    output  logic[XLEN-1:0] alu_word_in_b,
    output  OPCODE_ALU      alu_operation,
    output  logic           mux_alu_word_in_a,  // 1 for reg value, 0 for decoder value
    output  logic           mux_alu_word_in_b,  // 1 for reg value, 0 for decoder value

    // Instruction Fetch signals
    output  logic           instr_fetch_change_pc,
    output  logic[XLEN-1:0] instr_fetch_new_pc_value,
    output  logic           instr_fetch_halt_instr_fetch,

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

// logic [LOG2_XLEN-1:0]   bank_rd_reg1_index_nxt, bank_rd_reg1_index_ff;
// logic [LOG2_XLEN-1:0]   bank_rd_reg2_index_nxt, bank_rd_reg2_index_ff;
logic [LOG2_XLEN-1:0]   bank_wr_reg_index_nxt, bank_wr_reg_index_ff1, bank_wr_reg_index_ff2;
logic bank_wr_en_nxt, bank_wr_en_ff1, bank_wr_en_ff2;
logic [1:0] mux_bank_wr_reg_word_nxt, mux_bank_wr_reg_word_ff1, mux_bank_wr_reg_word_ff2;
OPCODE_ALU alu_operation_nxt, alu_operation_ff;
logic mux_alu_word_in_a_nxt, mux_alu_word_in_a_ff;
logic mux_alu_word_in_b_nxt, mux_alu_word_in_b_ff;
logic [XLEN-1:0] alu_word_in_b_nxt, alu_word_in_b_ff;

// LSU logic
logic[ADDR_WIDTH-1:0]       lsu_address_nxt,            lsu_address_ff;
logic[$clog2(XLEN/8)-1:0]   lsu_bytes_copied_nxt,       lsu_bytes_copied_ff;
logic                       lsu_write_op_nxt,           lsu_write_op_ff;
logic                       lsu_sign_extension_nxt,     lsu_sign_extension_ff;
logic                       mux_lsu_write_data_nxt,     mux_lsu_write_data_ff;
logic                       lsu_start_transaction_nxt,  lsu_start_transaction_ff;
logic                       mux_lsu_use_addr_adder_nxt, mux_lsu_use_addr_adder_ff;

// assign bank_rd_reg1_index = bank_rd_reg1_index_ff;
// assign bank_rd_reg2_index = bank_rd_reg2_index_ff;
assign bank_wr_reg_index = bank_wr_reg_index_ff2;
assign bank_wr_en = bank_wr_en_ff2;
assign mux_bank_wr_reg_word = mux_bank_wr_reg_word_ff2;
assign alu_operation = alu_operation_ff;
assign mux_alu_word_in_a = mux_alu_word_in_a_ff;
assign mux_alu_word_in_b = mux_alu_word_in_b_ff;
assign alu_word_in_b = alu_word_in_b_ff;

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
        // bank_rd_reg1_index_ff <= 0;
        // bank_rd_reg2_index_ff <= 0;
        bank_wr_reg_index_ff1 <= 0;
        bank_wr_reg_index_ff2 <= 0;
        bank_wr_en_ff1 <= 0;
        bank_wr_en_ff2 <= 0;
        mux_bank_wr_reg_word_ff1 <= 0;
        mux_bank_wr_reg_word_ff2 <= 0;
        alu_word_in_a <= 0;
        alu_word_in_b_ff <= 0;
        alu_operation_ff <= ADD;
        mux_alu_word_in_a_ff <= 0;
        mux_alu_word_in_b_ff <= 0;
        instr_fetch_change_pc <= 0;
        instr_fetch_new_pc_value <= 0;
        instr_fetch_halt_instr_fetch <= 0;

        // LSU
        lsu_address_ff              <= 0;
        lsu_bytes_copied_ff         <= 0;
        lsu_write_op_ff             <= 0;
        lsu_sign_extension_ff       <= 0;
        mux_lsu_write_data_ff       <= 0;
        lsu_start_transaction_ff    <= 0;
        mux_lsu_use_addr_adder_ff   <= 0;
    end
    else begin
        // bank_rd_reg1_index_ff <= bank_rd_reg1_index_nxt;
        // bank_rd_reg2_index_ff <= bank_rd_reg2_index_nxt;
        bank_wr_reg_index_ff1 <= bank_wr_reg_index_nxt;
        bank_wr_reg_index_ff2 <= bank_wr_reg_index_ff1;
        bank_wr_en_ff1 <= bank_wr_en_nxt;
        bank_wr_en_ff2 <= bank_wr_en_ff1;
        mux_bank_wr_reg_word_ff1 <= mux_bank_wr_reg_word_nxt;
        mux_bank_wr_reg_word_ff2 <= mux_bank_wr_reg_word_ff1;
        alu_word_in_a <= 0;
        alu_word_in_b_ff <= alu_word_in_b_nxt;
        alu_operation_ff <= alu_operation_nxt;
        mux_alu_word_in_a_ff <= mux_alu_word_in_a_nxt;
        mux_alu_word_in_b_ff <= mux_alu_word_in_b_nxt;
        instr_fetch_change_pc <= 0;
        instr_fetch_new_pc_value <= 0;
        instr_fetch_halt_instr_fetch <= 0;

        // LSU
        lsu_address_ff           <= lsu_address_nxt;
        lsu_bytes_copied_ff      <= lsu_bytes_copied_nxt;
        lsu_write_op_ff          <= lsu_write_op_nxt;
        lsu_sign_extension_ff    <= lsu_sign_extension_nxt;
        mux_lsu_write_data_ff    <= mux_lsu_write_data_nxt;
        lsu_start_transaction_ff <= lsu_start_transaction_nxt;
        mux_lsu_use_addr_adder_ff<= mux_lsu_use_addr_adder_nxt;
    end
end

logic [6:0] opcode, funct7;
logic [2:0] funct3;
logic [LOG2_XLEN-1:0] rd, rs1, rs2, shamt;
logic [11:0] imm;

always_comb begin : instr_type_decode
    opcode = instruction[6:0];
    instr_type = NONE;
    unique case (opcode)
        7'b0110011: instr_type = R;
        7'b0010011: instr_type = (instruction[13:12] == 2'b01) ? I_SHIFT : I; 
        7'b0000011: instr_type = I; // Load instruction
        7'b0100011: instr_type = S; // Store instruction
        default: instr_type = NONE; 
    endcase
end

always_comb begin : instr_param_decode
    rd = '0;
    funct3 = '0;
    rs1 = '0;
    rs2 = '0;
    funct7 = '0; 
    imm = '0;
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
            imm = instruction[31:20];            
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
            imm = {5'b0, instruction[31:25]} << 5 | {7'b0, instruction[11:7]};            
        end
    endcase
end

always_comb begin : instr_decode
    logic error_instruction_decoding; // Use to see if the instruction was correctly decoded in this block
    logic [XLEN-1:0] alu_word_in_b_temp;
    error_instruction_decoding = '0;

    alu_operation_nxt = NOP;   // Just to have less chance to produce something else than 0
    bank_rd_reg1_index = 0;
    bank_rd_reg2_index = 0;
    bank_wr_reg_index_nxt = 0;
    bank_wr_en_nxt = '0;
    alu_word_in_b_nxt = '0;
    alu_word_in_b_temp = {{20{imm[11]}}, imm};
    mux_bank_wr_reg_word_nxt = '0;
    mux_alu_word_in_a_nxt = '0;
    mux_alu_word_in_b_nxt = '0;

    // LSU
    lsu_address_nxt           = '0;
    lsu_bytes_copied_nxt      = '0;
    lsu_write_op_nxt          = '0;
    lsu_sign_extension_nxt    = '0;
    mux_lsu_write_data_nxt        = '0;
    lsu_start_transaction_nxt = '0;
    mux_lsu_use_addr_adder_nxt= '0;

    case ({opcode, funct3, funct7}) 
        {7'b0110011,3'b000, 7'd0}: begin    // ADD
            alu_operation_nxt = ADD;
        end
        {7'b0110011, 3'b000, 7'b0100000}: begin    // SUB
            alu_operation_nxt = SUB;            
        end
        {7'b0110011, 3'b001, 7'd0}: begin    // SLL
            alu_operation_nxt = SLL;
        end
        {7'b0110011, 3'b100, 7'd0}: begin    // XOR
            alu_operation_nxt = XOR;
        end
        {7'b0110011, 3'b101, 7'd0}: begin    // SRL
            alu_operation_nxt = SRL;
        end
        {7'b0110011, 3'b101, 7'b0100000}: begin    // SRL
            alu_operation_nxt = SRL;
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
        bank_rd_reg1_index = rs1;           //TODO Update once other type of instruction became available
        if (alu_operation_nxt != NOP) begin
            bank_rd_reg2_index = (instr_type == R) ? rs2 : '0;
            bank_wr_reg_index_nxt = rd;
            mux_bank_wr_reg_word_nxt= 2'd1;
            mux_alu_word_in_a_nxt = '1;
            mux_alu_word_in_b_nxt = (instr_type == R) ? '1 : '0;
            alu_word_in_b_nxt = alu_word_in_b_temp;
        end
        if (lsu_start_transaction_nxt) begin
            lsu_address_nxt = {{20{imm[11]}}, imm};
            mux_lsu_use_addr_adder_nxt = '1;
            if (lsu_write_op_nxt) begin
                bank_rd_reg2_index = rs2; 
                bank_wr_en_nxt = '0;
                mux_lsu_write_data_nxt = '1;
            end
            else begin
                mux_bank_wr_reg_word_nxt = 2'd2;
                bank_wr_reg_index_nxt = rd;                
            end
        end
    end
end

endmodule