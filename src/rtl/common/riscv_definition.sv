// File where all the types will be defined to be used by all module

typedef enum logic[1:0] { IDLE = 2'b00, BUSY = 2'b01, NONSEQ = 2'b10, SEQ = 2'b11 } HTRANS_TYPE;

typedef enum { NONE, R, I, I_SHIFT, S, B, U, J } RISCV_INSTR_TYPE;

typedef enum logic { IMM_VAL, REG_VAL } MUX_ALU_TYPE;

typedef enum logic[2:0] { DECODER_VAL, ALU_VAL, CLU_VAL, LSU_VAL, EARLY_ALU_VAL } MUX_BANK_TYPE;

typedef enum logic[3:0] { NOP, ADD, SUB, AND, OR, XOR, SLL, SRL, SRA } OPCODE_ALU;

typedef enum logic[2:0] { NOCMP, EQ, SLT, SLTU, GE, GEU } OPCODE_CLU;

typedef enum logic[1:0] { NORMAL, JUMP, BRANCH } MUX_PC;