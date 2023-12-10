
module TOP_MODULE (
    // TODO Import the different inputs of the DUT
);
	logic clk;
    logic rst;
	initial clk = 0;
	always #5 clk = ~clk;

    initial begin
        rst = 1;
        @(posedge clk)
        @(posedge clk)
        @(negedge clk)
        rst = 0;
    end

    DUT dut (.*);
    
endmodule