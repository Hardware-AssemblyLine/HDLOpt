module tb;
    localparam N = `WIDTH;
    reg [N-1:0] a, b, c;
    reg [3:0] op;
    reg [2:0] sel;
    integer fd, checked;
    `include "checker.svh"

    initial begin
        a = 0; b = 0; c = 0; op = 0; sel = 0;
        checked = 0;
`ifndef MUTATION
`ifdef VERILATOR
        $dumpfile("verilator.vcd");
`else
        $dumpfile("dut.vcd");
`endif
        $dumpvars(0, dut);
`endif
        #1;
`ifdef BOOTH
        tick();
        assert (valid === 0 && product === 0) else $fatal(1, "reset");
        rst = 1;
`endif
        fd = $fopen("vectors.txt", "r");
        while ($fscanf(fd, "%h %h %h %h %h", a, b, c, op, sel) == 5) begin
            #1;
            check_vector();
`ifdef VERILATOR
`ifndef MUTATION
            dut.monitor.observe();
`endif
`endif
            checked = checked + 1;
            #1;
        end
`ifdef BOOTH
        rst = 0;
        tick();
`endif
        $display("PASS %0d", checked);
        $finish;
    end
endmodule

`ifdef VERILATOR
`ifndef MUTATION
// Sample only after the assertion for this transaction has passed.
module observations;
    integer previous = -1;
    task automatic observe;
        `include "bins.svh"
    endtask
endmodule
bind `DUT observations monitor();
`endif
`endif
