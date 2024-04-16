
typedef enum logic[1:0] { IDLE = 2'b00, BUSY = 2'b01, NONSEQ = 2'b10, SEQ = 2'b11 } HTRANS_TYPE;

interface ahb_if #(
    ADDR_WIDTH=32,
    DATA_WIDTH=32
) ();

    // Manager signals
    logic[ADDR_WIDTH-1:0] haddr;
    logic[2:0] hsize;
    logic[DATA_WIDTH-1:0] hwdata;
    logic[DATA_WIDTH/8-1:0] hwstrb;
    HTRANS_TYPE htrans;
    logic hwrite;

    // Subordinate signals
    logic[DATA_WIDTH-1:0] hrdata;
    // logic hreadyout;
    logic hresp;

    // Multiplexor signals. Needed ?
    logic hready;

    modport master (
        output  haddr,
        output  hsize,
        output  hwdata,
        output  hwstrb,
        output  htrans,
        output  hwrite,
        input   hrdata,
        input   hresp,
        input   hready
    );

endinterface; 