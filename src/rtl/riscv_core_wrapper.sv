module riscv_core_wrapper #(
    parameter integer XLEN = 32,
    parameter integer LOG2_XLEN = 5,
    parameter integer ADDR_WIDTH=32,
    parameter integer DATA_WIDTH=32
) (
    input   logic           clk,
    input   logic           rst,
    input   logic[XLEN-1:0] new_pc_addr,
    input   logic           load_pc,
    // output  logic[XLEN-1:0] instr_fetch_addr,
    // output  logic           fetch_instr,
    // input   logic[XLEN-1:0] instr_fetch_value,
    // input   logic           instr_fetch_valid,

    // AHB Bus signals
    output  logic[ADDR_WIDTH-1:0]   i_bus_haddr,
    output  logic[2:0]              i_bus_hsize,
    output  logic[DATA_WIDTH-1:0]   i_bus_hwdata,
    output  logic[DATA_WIDTH/8-1:0] i_bus_hwstrb,
    output  HTRANS_TYPE             i_bus_htrans,
    output  logic                   i_bus_hwrite,
    input   logic[DATA_WIDTH-1:0]   i_bus_hrdata,
    input   logic                   i_bus_hresp,
    input   logic                   i_bus_hready
);

    ahb_if #(.ADDR_WIDTH(ADDR_WIDTH), .DATA_WIDTH(DATA_WIDTH), .SUBORDINATE_NB(1)) i_bus ();

    assign i_bus_haddr = i_bus.haddr;
    assign i_bus_hsize = i_bus.hsize;
    assign i_bus_hwdata = i_bus.hwdata;
    assign i_bus_hwstrb = i_bus.hwstrb;
    assign i_bus_htrans = i_bus.htrans;
    assign i_bus_hwrite = i_bus.hwrite;
    assign i_bus.hrdata = i_bus_hrdata;
    assign i_bus.hresp = i_bus_hresp;
    assign i_bus.hready = i_bus_hready;

    riscv_core #(.XLEN(XLEN), .LOG2_XLEN(LOG2_XLEN)) rv_core (
        .clk(clk),
        .rst(rst),
        .new_pc_addr(new_pc_addr),
        .load_pc(load_pc),
        // .instr_fetch_addr(instr_fetch_addr),
        // .fetch_instr(fetch_instr),
        // .instr_fetch_value(instr_fetch_value),
        // .instr_fetch_valid(instr_fetch_valid),
        .i_bus(i_bus)
    );

endmodule