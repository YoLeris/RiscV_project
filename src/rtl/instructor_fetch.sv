// Module that control the instruction AHB bus

module instructor_fetch #(
    parameter integer XLEN = 32
) (
    input   logic               clk,
    input   logic               rst,
    output  logic[XLEN-1:0]     instruction,
    output  logic[XLEN-1:0]     instr_pc,
    input   logic[XLEN-1:0]     pc_from_alu,
    input   logic               change_pc,
    // output  logic               pc_increment,
    input   logic               halt_instr_fetch,
    ahb_if_manager.master       i_bus
);

logic end_of_reset_ff1, end_of_reset_ff2, end_of_reset = '0;
logic second_fetch;
logic[XLEN-1:0] previous_pc, pc_nxt, pc_ff, pc_increment;

assign pc_increment = 32'h4;

// TODO Make sure the haddr does not change when the hready signal is low if NONSEQ has started. add corresponding assertion on the tb.
always_ff @( posedge clk, rst ) begin
    if (rst) begin
        end_of_reset <= '1;
        end_of_reset_ff1 <= '1;
        end_of_reset_ff2 <= '1;
        second_fetch <= '1;
        previous_pc <= '0;
        pc_ff <= '0;
    end
    else begin
        second_fetch <= end_of_reset;
        end_of_reset <= end_of_reset_ff1;
        end_of_reset_ff1 <= end_of_reset_ff2;
        end_of_reset_ff2 <= '0;
        previous_pc <= halt_instr_fetch ? previous_pc : pc_ff;
        pc_ff <= halt_instr_fetch ? pc_ff : pc_nxt;
    end
end

always_comb begin
    // If change_pc, switch to the new value else follow the ahb protocol
    pc_nxt = change_pc ? pc_from_alu 
                    //    : halt_instr_fetch ? previous_pc 
                                          : i_bus.hready ? (pc_ff + pc_increment) : pc_ff;
    i_bus.hsize = 3'b010;
    i_bus.hwdata = '0;
    i_bus.hwstrb = '0;
    i_bus.hwrite = '0;
    i_bus.haddr = halt_instr_fetch ? previous_pc : pc_ff;
    i_bus.htrans = NONSEQ;  // TODO: Need update to follow the AHB protocol
    instruction = i_bus.hrdata;     // TODO take into account if data is invalid (Have a way to halt the execution)
    // pc_increment = '0;
    instr_pc = '0;
    if (i_bus.hready) begin
        // pc_increment = '1;
        instr_pc = previous_pc;
    end
end
endmodule