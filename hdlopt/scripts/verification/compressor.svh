wire [N-1:0] sum, carry;
`DUT #(N) dut(a,b,c,sum,carry);
task automatic check_vector;
    reg [N+1:0] expected;
    begin
        expected = {2'b0,a} + {2'b0,b} + {2'b0,c};
        assert (({2'b0,sum} + {1'b0,carry,1'b0}) === expected && sum === (a ^ b ^ c))
            else $fatal(1,"CHECK_FAIL compressor vector %0d", checked);
    end
endtask
