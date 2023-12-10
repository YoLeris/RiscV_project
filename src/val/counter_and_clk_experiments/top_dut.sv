
module TOP_MODULE (
    input   logic           clk,
    input   logic           rst,
    output  logic [31:0]    cnt_val
);
	
logic [31:0] cnt_ff;

always_ff @( posedge clk, posedge rst ) begin
    if (rst) begin
        cnt_val <= 0;
    end
    else begin
        cnt_val <= cnt_ff;
    end
end

always_comb begin
    cnt_ff = cnt_val + 1;
end

endmodule