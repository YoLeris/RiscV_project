

typedef enum { NONE, R, I, I_SHIFT, S, B, U, J } RISCV_INSTR_TYPE;

module riscv_decoder #(
    parameter integer XLEN = 32,
    parameter integer LOG2_XLEN = 5
) (
    input   logic                   clk,
    input   logic                   rst,
    input   logic[XLEN-1:0]         instruction,
    input   logic                   instr_valid,
    output  logic [LOG2_XLEN-1:0]   bank_rd_reg1_index,
    output  logic [LOG2_XLEN-1:0]   bank_rd_reg2_index,
    output  logic [LOG2_XLEN-1:0]   bank_wr_reg_index,
    output  logic                   bank_wr_en,
    output  logic                   mux_bank_wr_reg_word,   // 1 for alu results
    output  logic[XLEN-1:0]         alu_word_in_a,
    output  logic[XLEN-1:0]         alu_word_in_b,
    output  OPCODE_ALU              alu_operation,
    output  logic                   mux_alu_word_in_a,  // 1 for reg value, 0 for decoder value
    output  logic                   mux_alu_word_in_b,  // 1 for reg value, 0 for decoder value
    output  logic                   instr_fetch_change_pc,
    output  logic[XLEN-1:0]         instr_fetch_new_pc_value,
    output  logic                   instr_fetch_halt_instr_fetch
);

RISCV_INSTR_TYPE instr_type;

// logic [LOG2_XLEN-1:0]   bank_rd_reg1_index_nxt, bank_rd_reg1_index_ff;
// logic [LOG2_XLEN-1:0]   bank_rd_reg2_index_nxt, bank_rd_reg2_index_ff;
logic [LOG2_XLEN-1:0]   bank_wr_reg_index_nxt, bank_wr_reg_index_ff1, bank_wr_reg_index_ff2;
logic bank_wr_en_nxt, bank_wr_en_ff1, bank_wr_en_ff2;
logic mux_bank_wr_reg_word_nxt, mux_bank_wr_reg_word_ff1, mux_bank_wr_reg_word_ff2;
OPCODE_ALU alu_operation_nxt, alu_operation_ff;
logic mux_alu_word_in_a_nxt, mux_alu_word_in_a_ff;
logic mux_alu_word_in_b_nxt, mux_alu_word_in_b_ff;
logic [XLEN-1:0] alu_word_in_b_nxt, alu_word_in_b_ff;

// assign bank_rd_reg1_index = bank_rd_reg1_index_ff;
// assign bank_rd_reg2_index = bank_rd_reg2_index_ff;
assign bank_wr_reg_index = bank_wr_reg_index_ff2;
assign bank_wr_en = bank_wr_en_ff2;
assign mux_bank_wr_reg_word = mux_bank_wr_reg_word_ff2;
assign alu_operation = alu_operation_ff;
assign mux_alu_word_in_a = mux_alu_word_in_a_ff;
assign mux_alu_word_in_b = mux_alu_word_in_b_ff;
assign alu_word_in_b = alu_word_in_b_ff;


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
    endcase
end

always_comb begin : instr_decode
    logic error_instruction_decoding; // Use to see if the instruction was correctly decoded in this block
    logic [XLEN-1:0] alu_word_in_b_temp;
    error_instruction_decoding = '0;

    alu_operation_nxt = AND;   // Just to have less chance to produce something else than 0
    bank_rd_reg1_index = 0;
    bank_rd_reg2_index = 0;
    bank_wr_reg_index_nxt = 0;
    bank_wr_en_nxt = '0;
    alu_word_in_b_nxt = '0;
    alu_word_in_b_temp = {{20{imm[11]}}, imm};
    mux_bank_wr_reg_word_nxt = '0;
    mux_alu_word_in_a_nxt = '0;
    mux_alu_word_in_b_nxt = '0;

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
        default: begin
            error_instruction_decoding = '1;
        end 
    endcase

    if (!error_instruction_decoding) begin
        bank_rd_reg1_index = rs1;           //TODO Update once other type of instruction became available
        bank_rd_reg2_index = (instr_type == R) ? rs2 : '0;
        bank_wr_reg_index_nxt = rd;
        bank_wr_en_nxt = '1;
        mux_bank_wr_reg_word_nxt = '1;
        mux_alu_word_in_a_nxt = '1;
        mux_alu_word_in_b_nxt = (instr_type == R) ? '1 : '0;
        alu_word_in_b_nxt = alu_word_in_b_temp;
    end
end

endmodule