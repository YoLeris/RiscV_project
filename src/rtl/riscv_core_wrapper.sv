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

    // AHB Instr Bus signals
    output  logic[ADDR_WIDTH-1:0]   i_bus_haddr,
    output  logic[2:0]              i_bus_hsize,
    output  logic[DATA_WIDTH-1:0]   i_bus_hwdata,
    output  logic[DATA_WIDTH/8-1:0] i_bus_hwstrb,
    output  HTRANS_TYPE             i_bus_htrans,
    output  logic                   i_bus_hwrite,
    output  logic                   i_bus_hready,
    input   logic[DATA_WIDTH-1:0]   i_bus_hrdata,
    input   logic                   i_bus_hresp,
    input   logic                   i_bus_hreadyout,
    
    // AHB data Bus signals
    output  logic[ADDR_WIDTH-1:0]   d_bus_haddr,
    output  logic[2:0]              d_bus_hsize,
    output  logic[DATA_WIDTH-1:0]   d_bus_hwdata,
    output  logic[DATA_WIDTH/8-1:0] d_bus_hwstrb,
    output  HTRANS_TYPE             d_bus_htrans,
    output  logic                   d_bus_hwrite,
    output  logic                   d_bus_hready,
    input   logic[DATA_WIDTH-1:0]   d_bus_hrdata,
    input   logic                   d_bus_hresp,
    input   logic                   d_bus_hreadyout
);

    ahb_if_subordinate #(.ADDR_WIDTH(ADDR_WIDTH), .DATA_WIDTH(DATA_WIDTH)) i_bus ();
    ahb_if_subordinate #(.ADDR_WIDTH(ADDR_WIDTH), .DATA_WIDTH(DATA_WIDTH)) d_bus ();

    assign i_bus_haddr = i_bus.haddr;
    assign i_bus_hsize = i_bus.hsize;
    assign i_bus_hwdata = i_bus.hwdata;
    assign i_bus_hwstrb = i_bus.hwstrb;
    assign i_bus_htrans = i_bus.htrans;
    assign i_bus_hwrite = i_bus.hwrite;
    assign i_bus_hready = i_bus.hready;
    assign i_bus.hrdata = i_bus_hrdata;
    assign i_bus.hresp = i_bus_hresp;
    assign i_bus.hreadyout = i_bus_hreadyout;
    
    assign d_bus_haddr = d_bus.haddr;
    assign d_bus_hsize = d_bus.hsize;
    assign d_bus_hwdata = d_bus.hwdata;
    assign d_bus_hwstrb = d_bus.hwstrb;
    assign d_bus_htrans = d_bus.htrans;
    assign d_bus_hwrite = d_bus.hwrite;
    assign d_bus_hready = d_bus.hready;
    assign d_bus.hrdata = d_bus_hrdata;
    assign d_bus.hresp = d_bus_hresp;
    assign d_bus.hreadyout = d_bus_hreadyout;

    riscv_core #(.XLEN(XLEN), .LOG2_XLEN(LOG2_XLEN)) rv_core (
        .clk(clk),
        .rst(rst),
        .new_pc_addr(new_pc_addr),
        .load_pc(load_pc),
        .i_bus(i_bus),
        .d_bus(d_bus)
    );

endmodule