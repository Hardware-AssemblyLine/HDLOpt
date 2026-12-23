wire [15:0] result;
wire carry;
csa_16bit dut(a,b,c[0],sel[0],carry,result);
task automatic check_vector;
    reg [16:0] expected;
    begin
        // M is conditionally complemented with a matching carry-in.
        expected = {1'b0,b[14:0],c[0]};
        if (sel[0]) expected = expected + 17'h10000 - {1'b0,a};
        else expected = expected + {1'b0,a};
        assert ({carry,result} === expected) else $fatal(1,"CHECK_FAIL chain vector %0d",checked);
    end
endtask
