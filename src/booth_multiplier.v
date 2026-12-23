module booth_multiplier #(parameter N = 2) (  // N is parameter for bit width
    input clk,
    input rst,
    input start,
    input signed [N-1:0] X,        // N-bit in X
    input signed [N-1:0] Y,        // N-bit in Y
    output reg signed [2*N-1:0] Z, // 2*N-bit out Z
    output reg valid
);
    // One radix-2 step per cycle. The extra sign bit represents -MIN_INT.
    localparam W = $clog2(N+1);
    reg [W-1:0] remaining;
    reg q0;
    reg signed [N-1:0] operand;
    wire signed [N-1:0] next_acc, next_Q;
    wire next_q0;
    booth_substep #(N) step (
        .acc(Z[2*N-1:N]), .Q(Z[N-1:0]), .q0(q0), .B(operand),
        .next_acc(next_acc), .next_Q(next_Q), .q0_next(next_q0)
    );

    always @(posedge clk or negedge rst) begin
        if (!rst) begin
            Z <= 0;
            valid <= 0;
            q0 <= 0;
            operand <= 0;
            remaining <= 0;
        end else begin
            valid <= 0;
            if (remaining != 0) begin
                Z <= {next_acc, next_Q};
                q0 <= next_q0;
                remaining <= remaining - 1'b1;
                valid <= (remaining == 1);
            end else if (start) begin
                operand <= Y;
                Z <= {{N{1'b0}}, X};
                q0 <= 0;
                remaining <= N[W-1:0];
            end
        end
    end
endmodule
