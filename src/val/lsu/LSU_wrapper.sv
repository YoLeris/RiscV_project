module LSU_wrapper #(
    parameter integer XLEN = 32,
    parameter integer ADDR_WIDTH=32,
    parameter integer LOG2_XLEN = $clog2(XLEN)
) (
    input   logic                       clk,
    input   logic                       rst,
    input   logic[ADDR_WIDTH-1:0]       address,
    input   logic[$clog2(XLEN/8)-1:0]   bytes_copied,
    input   logic                       write_op,    // 1 for write, 0 for read
    input   logic                       sign_extension, // 1 for signed, 0 for unsigned
    input   logic[XLEN-1:0]             write_data,
    input   logic                       start_transaction,
    output  logic[XLEN-1:0]             read_data,
    output  logic                       load_store_done,
    output  logic                       load_store_started,
    output  logic                       misaligned_access_execption,
    // AHB data Bus signals
    output  logic[ADDR_WIDTH-1:0]   d_bus_haddr,
    output  logic[2:0]              d_bus_hsize,
    output  logic[XLEN-1:0]   d_bus_hwdata,
    output  logic[XLEN/8-1:0] d_bus_hwstrb,
    output  HTRANS_TYPE             d_bus_htrans,
    output  logic                   d_bus_hwrite,
    input   logic[XLEN-1:0]   d_bus_hrdata,
    input   logic                   d_bus_hresp,
    input   logic                   d_bus_hready
);

    ahb_if_manager #(.ADDR_WIDTH(ADDR_WIDTH), .DATA_WIDTH(XLEN)) d_bus ();
    
    assign d_bus_haddr = d_bus.haddr;
    assign d_bus_hsize = d_bus.hsize;
    assign d_bus_hwdata = d_bus.hwdata;
    assign d_bus_hwstrb = d_bus.hwstrb;
    assign d_bus_htrans = d_bus.htrans;
    assign d_bus_hwrite = d_bus.hwrite;
    assign d_bus.hrdata = d_bus_hrdata;
    assign d_bus.hresp = d_bus_hresp;
    assign d_bus.hready = d_bus_hready;

    LSU #(.XLEN(XLEN), .ADDR_WIDTH(ADDR_WIDTH)) lsu (
        .clk(clk),
        .rst(rst),
        .address(address),
        .bytes_copied(bytes_copied),
        .write_op(write_op),
        .sign_extension(sign_extension),
        .write_data(write_data),
        .start_transaction(start_transaction),
        .read_data(read_data),
        .load_store_done(load_store_done),
        .load_store_started(load_store_started),
        .misaligned_access_execption(misaligned_access_execption),
        .bus(d_bus)
    );

endmodule