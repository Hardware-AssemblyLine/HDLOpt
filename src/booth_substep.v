module booth_substep #(parameter N = 8) (
    input wire signed [N-1:0] acc,       // current value of accumulator
    input wire signed [N-1:0] Q,         // current value of Q (initially the multiplier)
    input wire q0,                       // current value of q-1 th bit
    input wire signed [N-1:0] B,         // the multiplicand

    output reg signed [N-1:0] next_acc,  // next accumulator value || value of N MSB's of 2N bit output [2N-1:N]
    output reg signed [N-1:0] next_Q,    // next value of Q || value of N LSB's of 2N bit output [N-1:0]
    output reg q0_next                   // next value of q-1 th bit
);
    reg signed [N:0] partial;
    always @(*) begin
        case ({Q[0], q0})
            2'b10: partial = acc - B;
            2'b01: partial = acc + B;
            default: partial = {acc[N-1], acc};
        endcase
        {next_acc, next_Q, q0_next} = {partial, Q};
    end
endmodule
