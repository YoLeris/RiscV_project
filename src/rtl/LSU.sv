
// typedef enum logic[2:0] { LB, LBU, LH, LHU, LW } OPCODE_LSU;

module LSU #(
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
    ahb_if_manager.master               bus
);

logic load_store_done_nxt;
logic waiting_bus_resp, bus_resp_received;
logic wait_read;
logic[$clog2(XLEN/8)-1:0] bytes_tr;
logic sign_extension_tr;
logic[ADDR_WIDTH-1:0] address_tr;
logic[XLEN-1:0] read_data_nxt;

assign bus.hsize = 3'd2;
assign read_data = read_data_nxt;

always_ff @( posedge clk, rst ) begin
    if (rst) begin
        load_store_done <= '0;
        load_store_started <= '0;
        // read_data <= '0;
        waiting_bus_resp <= '0;
        wait_read <= '0;
        bytes_tr <= '0;
        address_tr <= '0;
        sign_extension_tr <= '0;
    end
    else begin
        load_store_done <= load_store_done_nxt;
        // read_data <= read_data_nxt;
        waiting_bus_resp <= (!bus_resp_received && waiting_bus_resp) | start_transaction;
        // read_data <= bus_resp_received & wait_read ? bus.hrdata : '0;
        wait_read <= !write_op;
        load_store_started <= start_transaction && bus.hready;
        bytes_tr <= (start_transaction && bus.hready) ? bytes_copied : bytes_tr;
        sign_extension_tr <= (start_transaction && bus.hready) ? sign_extension : sign_extension_tr;
        address_tr <= (start_transaction && bus.hready) ? address : address_tr;
    end
end

always_comb begin
    read_data_nxt = '0;
    bus.htrans = start_transaction ? NONSEQ : IDLE;
    bus.haddr = start_transaction ? (address & (~(32'h3))) : '0;
    bus.hwdata = '0;
    bus.hwstrb = '0;
    bus.hwrite = write_op ? 1'b1 : 1'b0;
    bus_resp_received = waiting_bus_resp ? bus.hready : '0;
    load_store_done_nxt = waiting_bus_resp && bus.hready;
    if (write_op) begin
        case (bytes_copied)
            2'b10: begin
                bus.hwdata = write_data;
                bus.hwstrb = 4'hf;
            end
            2'b01: begin                
                bus.hwdata = (write_data & 32'hffff) << ((address & 32'h2) << 3);
                bus.hwstrb = 4'h3 << (address & 32'h2);
            end 
            2'b00: begin
                bus.hwdata = (write_data & 32'hff) << ((address & 32'h3) << 3);
                bus.hwstrb = 4'h1 << (address & 32'h3);
            end 
            default:;
        endcase
        
    end
    if (bus_resp_received & wait_read) begin
        case (bytes_tr)
            2'b10: read_data_nxt = bus.hrdata;
            2'b01: begin
                read_data_nxt = (bus.hrdata >> ((address_tr & 32'h2) << 3)) & 32'hffff;
                if (sign_extension_tr && ((read_data_nxt & 32'h8000) == 32'h8000)) begin
                    read_data_nxt |= 32'hffff0000;
                end
            end 
            2'b00: begin
                read_data_nxt = (bus.hrdata >> ((address_tr & 32'h3) << 3)) & 32'h0000ff;
                if (sign_extension_tr && ((read_data_nxt & 32'h80) == 32'h80)) begin
                    read_data_nxt |= 32'hffffff00;
                end
            end 
            default: read_data_nxt = '0; 
        endcase
    end
end


endmodule