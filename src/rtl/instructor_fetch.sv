
//TODO Add test to check that PC doesn't increase if instr_valid is low

module instructor_fetch #(
    parameter integer XLEN = 32
) (
    input   logic               clk,
    input   logic               rst,
    output  logic[XLEN-1:0]     instr_addr,
    output  logic               fetch_instr,
    input   logic[XLEN-1:0]     load_pc_addr,
    input   logic               load_pc,
    input   logic               instr_valid,
    input   logic               halt_instr_fetch,
    input   logic[XLEN-1:0]     new_pc_value,
    input   logic               change_pc
);

logic[XLEN-1:0] pc, pc_nxt, initial_pc;
logic new_fetch_instr;
logic end_of_reset_ff1, end_of_reset_ff2, end_of_reset = '0;

always_ff @( posedge clk, rst ) begin
    if (rst) begin
        instr_addr <= 0;
        fetch_instr <= 0;
        if (load_pc) begin
            initial_pc <= load_pc_addr;
        end
        end_of_reset <= '1;
        end_of_reset_ff1 <= '1;
        end_of_reset_ff2 <= '1;
    end
    else begin
        fetch_instr <= end_of_reset ? '0 : new_fetch_instr;
        if (change_pc) begin
            instr_addr <= new_pc_value;
            pc <= new_pc_value;
        end else begin
            instr_addr <= pc;
            pc <= pc_nxt;
        end
        end_of_reset <= end_of_reset_ff1;
        end_of_reset_ff1 <= '0;
        // end_of_reset_ff2 <= '0;
    end
end

// always_ff @( negedge rst ) begin : end_of_reset_block
//     // end_of_reset <= '1;
//     end_of_reset_ff1 <= '1;
//     end_of_reset_ff2 <= '1;
// end

always_comb begin
    pc_nxt = pc;
    new_fetch_instr = 1'b0;
    if (!halt_instr_fetch) begin
        new_fetch_instr = 1'b1;
        if (instr_valid) begin
            pc_nxt = pc + 4;
        end
    end 
end
endmodule