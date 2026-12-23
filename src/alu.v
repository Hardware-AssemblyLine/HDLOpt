module alu #(parameter N = 2) (
    input [N-1:0] A, B,  // Operands
    input [3:0] opcode,      // Operation code
    input [2:0] sel,         // Selection signal for adder, subtractor, multiplier, etc.
    output reg [N-1:0] result, // Result
    output reg [2*N-1:0] mult_result, // Result
    output reg zero, carry, overflow, sign // Flags
);

    // Shift by B, sel[0] selects right, sel[1] selects sign fill.
    // Subtraction carry denotes borrow. Inactive result buses read zero.
    always @(*) begin
        result = 0;
        mult_result = 0;
        carry = 0;
        overflow = 0;
        case (opcode)
            0: begin
                {carry, result} = A + B;
                overflow = (A[N-1] == B[N-1]) && (result[N-1] != A[N-1]);
            end
            1: begin
                {carry, result} = A - B;
                overflow = (A[N-1] != B[N-1]) && (result[N-1] != A[N-1]);
            end
            2: result = A & B;
            3: result = A | B;
            4: result = A ^ B;
            5: result = ~A;
            6: begin
                if (!sel[0]) result = A << B;
                else if (sel[1]) result = $signed(A) >>> B;
                else result = A >> B;
            end
            9: mult_result = A * B;
            default: result = 0;
        endcase
        zero = (result == 0);
        sign = result[N-1];
    end
endmodule
