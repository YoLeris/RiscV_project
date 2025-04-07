// Standard Multiplexor to handle APB bus protocol

module Multiplexor #(
    ADDR_WIDTH=32,
    DATA_WIDTH=32, 
    SUBORDINATE_NB=1
) (
    input logic                 clk,
    input logic                 rst,
    ahb_if_multiplexor.master   bus
);

logic transfer_in_progress, transfer_in_progress_nxt;
logic multiple_subordinate_selected;

always_ff @( posedge clk, posedge rst ) begin
    if (rst) begin
        transfer_in_progress <= '0;
    end
    else begin
        transfer_in_progress <= transfer_in_progress_nxt;
    end
end

always_comb begin 
    logic[SUBORDINATE_NB-1:0] temp_sel;
    multiple_subordinate_selected = '0;
    bus.hready = '0;
    bus.hrdata = '0;
    bus.hresp = '0;
    temp_sel = bus.hsel;

    if (transfer_in_progress) begin
        if (|bus.hsel) begin
            for (int i = 0; i < SUBORDINATE_NB; i++) begin
                if (bus.hsel[i] == 1'b1) begin
                    temp_sel &= (~(1 << i));
                    if (|temp_sel) begin
                        multiple_subordinate_selected = '1; //  TODO Add assertion to make sure it never goes high
                    end 
                    else begin
                        bus.hready |= bus.hreadyout[i];
                        if (bus.hready) begin
                            bus.hrdata = bus.hrdata_sub[i];
                            bus.hresp = bus.hresp_sub[i];
                        end
                    end
                end
            end
        end
    end
    else begin
        // After the reset always set the hready high for the first transfer to start, then all cycle after that must have a transfer in.
        // When receiving a IDLE transfer the subordinate must send back hreadyout.
        bus.hready = !rst;
    end
    transfer_in_progress_nxt = 1;
end


endmodule