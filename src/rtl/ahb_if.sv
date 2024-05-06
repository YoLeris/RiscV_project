
typedef enum logic[1:0] { IDLE = 2'b00, BUSY = 2'b01, NONSEQ = 2'b10, SEQ = 2'b11 } HTRANS_TYPE;

localparam INSTR_FETCH = 0;

interface ahb_if #(
    ADDR_WIDTH=32,
    DATA_WIDTH=32,
    SUBORDINATE_NB=1
) ();

    // Manager signals
    logic[ADDR_WIDTH-1:0] haddr;
    logic[2:0] hsize;
    logic[DATA_WIDTH-1:0] hwdata;
    logic[DATA_WIDTH/8-1:0] hwstrb;
    HTRANS_TYPE htrans;
    logic hwrite;

    // Subordinate signals
    logic[DATA_WIDTH-1:0] hrdata;//[SUBORDINATE_NB-1:0];
    logic hreadyout;//[SUBORDINATE_NB-1:0];
    logic hresp;//[SUBORDINATE_NB-1:0];

    // Multiplexor signals.
    logic hready;

    // Decoder signals
    logic hsel[SUBORDINATE_NB-1:0];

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