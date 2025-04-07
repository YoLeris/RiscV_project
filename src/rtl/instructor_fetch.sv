// Module that control the instruction AHB bus

module instructor_fetch #(
    parameter integer XLEN = 32
) (
    input   logic               clk,
    input   logic               rst,
    output  logic[XLEN-1:0]     instruction,
    output  logic               instr_valid,
    output  logic[XLEN-1:0]     instr_pc,
    input   logic[XLEN-1:0]     pc,
    output  logic               pc_increment,
    input   logic               halt_instr_fetch,
    ahb_if_manager.master       i_bus
);

logic end_of_reset_ff1, end_of_reset_ff2, end_of_reset = '0;
logic second_fetch;
logic[XLEN-1:0] previous_pc;
HTRANS_TYPE htrans_ff, htrans_nxt;

// TODO Make sure the haddr does not change when the hready signal is low if NONSEQ has started. add corresponding assertion on the tb.
always_ff @( posedge clk, rst ) begin
    if (rst) begin
        end_of_reset <= '1;
        end_of_reset_ff1 <= '1;
        end_of_reset_ff2 <= '1;
        second_fetch <= '1;
        previous_pc <= '0;
    end
    else begin
        second_fetch <= end_of_reset;
        end_of_reset <= end_of_reset_ff1;
        end_of_reset_ff1 <= end_of_reset_ff2;
        end_of_reset_ff2 <= '0;
        previous_pc <= pc;
    end
end

always_comb begin
    htrans_nxt = halt_instr_fetch ? IDLE : NONSEQ;
    i_bus.hsize = 3'b010;
    i_bus.hwdata = '0;
    i_bus.hwstrb = '0;
    i_bus.hwrite = '0;
    i_bus.haddr = pc;
    i_bus.htrans = halt_instr_fetch | rst ? IDLE : NONSEQ;;
    instruction = i_bus.hrdata;     // TODO take into account if data is invalid (Have a way to halt the execution)
    instr_valid = i_bus.hready;
    pc_increment = '0;
    instr_pc = '0;
    if (instr_valid) begin
        pc_increment = '1;
        instr_pc = previous_pc;
    end
end
endmodule