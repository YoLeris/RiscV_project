
typedef enum logic[1:0] { IDLE = 2'b00, BUSY = 2'b01, NONSEQ = 2'b10, SEQ = 2'b11 } HTRANS_TYPE;

localparam INSTR_FETCH = 0;

interface ahb_if_manager #(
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

    // Multiplexor signals
    logic[DATA_WIDTH-1:0] hrdata;
    logic hresp;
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

    modport slave (
        output  hrdata,
        output  hresp,
        output  hready,
        input   haddr,
        input   hsize,
        input   hwdata,
        input   hwstrb,
        input   htrans,
        input   hwrite
    );

endinterface; 

interface ahb_if_subordinate #(
    ADDR_WIDTH=32,
    DATA_WIDTH=32
) ();

    // Subordinate signals
    logic[DATA_WIDTH-1:0] hrdata;
    logic hreadyout;
    logic hresp;

    // Manager signals
    logic[ADDR_WIDTH-1:0] haddr;
    logic[2:0] hsize;
    logic[DATA_WIDTH-1:0] hwdata;
    logic[DATA_WIDTH/8-1:0] hwstrb;
    HTRANS_TYPE htrans;
    logic hwrite;

    // Multiplexor signals.
    logic hready;

    // Modport to connect to the subordinate
    modport master (
        output  hrdata,
        output  hresp,
        output  hreadyout,
        input   haddr,
        input   hsize,
        input   hwdata,
        input   hwstrb,
        input   htrans,
        input   hwrite,
        input   hready
    );

    modport slave (
        output  haddr,
        output  hsize,
        output  hwdata,
        output  hwstrb,
        output  htrans,
        output  hwrite,
        output  hready,
        input   hrdata,
        input   hresp,
        input   hreadyout
    );

endinterface; 

interface ahb_if_decoder #(
    ADDR_WIDTH=32,
    DATA_WIDTH=32, 
    SUBORDINATE_NB=1
) ();

    // Decoder signals
    logic hsel_sub[SUBORDINATE_NB-1:0];
    logic hsel_mult[SUBORDINATE_NB-1:0];

    // Manager signals
    logic[ADDR_WIDTH-1:0] haddr;

    modport master (
        output  hsel_sub,
        output  hsel_mult,
        input   haddr
    );
    
    modport slave (
        output  haddr,
        input   hsel_sub,
        input   hsel_mult
    );

endinterface;

interface ahb_if_multiplexor #(
    ADDR_WIDTH=32,
    DATA_WIDTH=32, 
    SUBORDINATE_NB=1
) ();

    // Multiplexor signals.
    logic hready;
    logic[DATA_WIDTH-1:0] hrdata;
    logic hresp;
    
    // Subordinate signals
    logic[DATA_WIDTH-1:0] hrdata_sub[SUBORDINATE_NB-1:0];
    logic hreadyout[SUBORDINATE_NB-1:0];
    logic hresp_sub[SUBORDINATE_NB-1:0];

    // Decoder signals
    logic[SUBORDINATE_NB-1:0] hsel;

    // // Manager signals
    // HTRANS_TYPE htrans;

    modport master (
        output  hready,
        output  hrdata,
        output  hresp,
        input   hrdata_sub,
        input   hreadyout,
        input   hresp_sub,
        input   hsel
        // input   htrans
    );

    modport slave (
        output  hrdata_sub,
        output  hreadyout,
        output  hresp_sub,
        output  hsel,
        // output  htrans,
        input   hready,
        input   hrdata,
        input   hresp
    );

endinterface;