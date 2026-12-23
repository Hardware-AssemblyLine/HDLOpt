wire [N-1:0] result;
wire [2*N-1:0] mult;
wire zero, carry, overflow, sign;
alu #(N) dut(a,b,op,sel,result,mult,zero,carry,overflow,sign);

function automatic [2*N-1:0] unsigned_product(
    input [N-1:0] x, input [N-1:0] y
);
    reg [2*N-1:0] total;
    begin
        total = 0;
        for (integer bitno=0; bitno<N; bitno=bitno+1)
            if (y[bitno]) total = total + ({{N{1'b0}},x} << bitno);
        unsigned_product = total;
    end
endfunction

task automatic check_vector;
    reg [N-1:0] r;
    reg [2*N-1:0] m;
    reg signed [N:0] exact;
    reg cy, ov;
    begin
        r = 0; m = 0; cy = 0; ov = 0;
        case (op)
            0,1: begin
                exact = {a[N-1],a};
                if (op == 0) begin
                    exact = exact + {b[N-1],b};
                    cy = a > ~b;
                end else begin
                    exact = exact - {b[N-1],b};
                    cy = a < b;
                end
                r = exact[N-1:0];
                ov = exact[N] != exact[N-1];
            end
            2: r = a & b;
            3: r = a | b;
            4: r = a ^ b;
            5: r = ~a;
            6: begin
                r = a;
                for (integer i=0; i<N && i<b; i=i+1)
                    if (sel[0]) r = {sel[1] & r[N-1],r[N-1:1]};
                    else r = {r[N-2:0],1'b0};
            end
            9: m = unsigned_product(a,b);
            default: r = 0;
        endcase
        assert ({result,mult,zero,carry,overflow,sign} === {r,m,(r == 0),cy,ov,r[N-1]})
            else $fatal(1,"CHECK_FAIL ALU vector %0d", checked);
    end
endtask
