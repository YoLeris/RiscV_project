
//TODO Add test to check that PC doesn't increase if instr_valid is low



module instructor_fetch #(
    parameter integer XLEN = 32
) (
    input   logic               clk,
    input   logic               rst,
    // output  logic[XLEN-1:0]     instr_addr,
    // output  logic               fetch_instr,
    output  logic[XLEN-1:0]     instruction,
    output  logic[XLEN-1:0]     PC,
    input   logic[XLEN-1:0]     load_pc_addr,
    input   logic               load_pc,
    // input   logic               instr_valid,
    input   logic               halt_instr_fetch,
    input   logic[XLEN-1:0]     new_pc_value,
    input   logic               change_pc,
    ahb_if.master               i_bus
);

logic[XLEN-1:0] actual_pc, initial_pc, next_pc;
logic[XLEN-1:0] prev_instr;
logic new_fetch_instr;
logic end_of_reset_ff1, end_of_reset_ff2, end_of_reset = '0;

// assign i_bus.hsize = 3'b010;

always_ff @( posedge clk, rst ) begin
    if (rst) begin
        // instr_addr <= 0;
        // fetch_instr <= 0;
        i_bus.haddr <= '0;
        i_bus.htrans <= IDLE;
        // instruction <= '0;
        if (load_pc) begin
            initial_pc <= load_pc_addr;
        end
        end_of_reset <= '1;
        end_of_reset_ff1 <= '1;
        end_of_reset_ff2 <= '1;
    end
    else begin
        // fetch_instr <= end_of_reset ? '0 : new_fetch_instr;
        i_bus.htrans <= end_of_reset_ff1 ? IDLE : NONSEQ;
        if (change_pc) begin
            // instr_addr <= new_pc_value;
            i_bus.haddr <= new_pc_value;
        end else begin
            // instr_addr <= pc;
            i_bus.haddr <=end_of_reset ? actual_pc : next_pc;
        end
        PC <= actual_pc;
        end_of_reset <= end_of_reset_ff1;
        end_of_reset_ff1 <= end_of_reset_ff2;
        end_of_reset_ff2 <= '0;
    end
end

// always_ff @( negedge rst ) begin : end_of_reset_block
//     // end_of_reset <= '1;
//     end_of_reset_ff1 <= '1;
//     end_of_reset_ff2 <= '1;
// end

always_comb begin
    actual_pc = PC;
    next_pc = i_bus.haddr;
    new_fetch_instr = 1'b0;
    i_bus.hsize = 3'b010;
    i_bus.hwdata = '0;
    i_bus.hwstrb = '0;
    i_bus.hwrite = '0;
    instruction = i_bus.hrdata;     // TODO take into account if data is invalid (Have a way to halt the execution)
    if (!halt_instr_fetch) begin
        new_fetch_instr = 1'b1;
        // If valid data transfer received
        if (i_bus.hready) begin     // TODO use hresp
            actual_pc = next_pc;
            next_pc = next_pc + 4;
        end
    end 
end
endmodule