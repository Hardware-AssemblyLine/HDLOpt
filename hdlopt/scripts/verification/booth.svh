reg clk = 0, rst = 0, start = 0;
wire [2*N-1:0] product;
wire valid;
booth_multiplier #(N) dut(clk,rst,start,a,b,product,valid);
task automatic tick;
    begin
        #1 clk = 1; #1 clk = 0; #1;
    end
endtask
task automatic check_vector;
    reg signed [2*N-1:0] expected;
    begin
        expected = $signed(a) * $signed(b);
        start = 1;
        tick();
        start = 0;
        for (integer i=0; i<N; i=i+1) begin
            assert (valid === 0) else $fatal(1,"CHECK_FAIL early valid");
            assert ({dut.step.Q[0],dut.step.q0} === {a[i],i==0 ? 1'b0 : a[i-1]})
                else $fatal(1,"CHECK_FAIL Booth pair");
            tick();
        end
        assert (valid === 1 && product === expected)
            else $fatal(1,"CHECK_FAIL Booth %h * %h got %h expected %h",a,b,product,expected);
        tick();
        assert (valid === 0) else $fatal(1,"CHECK_FAIL late valid");
    end
endtask
