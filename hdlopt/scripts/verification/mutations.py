"""One substitution per private RTL copy. Only checker failures count as kills."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Fault:
    name: str
    top: str
    module: str
    original: str
    replacement: str

    def inject(self, directory: Path) -> None:
        path = directory / (self.module + ".v")
        source = path.read_bytes()
        if source.count(self.original.encode()) != 1:
            raise ValueError(f"nonunique mutation site: {self.name}")
        path.write_bytes(
            source.replace(self.original.encode(), self.replacement.encode())
        )


BOOTH = "booth_multiplier"
CHAIN = "csa_16bit"
CSA = "carry_save_adder"
FAULTS = (
    Fault("invert borrow", "alu", "alu", "A - B;", "A - B; carry = ~carry;"),
    Fault("wrong overflow sign", "alu", "alu", "A[N-1] == B[N-1]", "A[N-1] != B[N-1]"),
    Fault("zero-fill signed shift", "alu", "alu", "$signed(A) >>> B", "A >> B"),
    Fault(
        "swap recoding actions",
        BOOTH,
        "booth_substep",
        "case ({Q[0], q0})",
        "case ({q0, Q[0]})",
    ),
    Fault(
        "truncate accumulator",
        BOOTH,
        "booth_substep",
        "{partial, Q}",
        "{partial[N-1], partial[N-1:0], Q}",
    ),
    Fault("early valid", BOOTH, BOOTH, "remaining == 1", "remaining == 2"),
    Fault(
        "out-of-range input bit",
        BOOTH,
        BOOTH,
        "{{N{1'b0}}, X}",
        "{{N{1'b0}}, X[N], X[N-2:0]}",
    ),
    Fault("drop majority term", CSA, "full_adder", "c1 | c2", "c1"),
    Fault("OR instead of XOR", CSA, "half_adder", "a ^ b", "a | b"),
    Fault("disable subtract inversion", CHAIN, "csa", ".i1(ctrl)", ".i1(1'b0)"),
    Fault("penultimate carry tap", CHAIN, CHAIN, "Q = temp[15]", "Q = temp[14]"),
    Fault(
        "drop stage 8 carry",
        CHAIN,
        CHAIN,
        ".cin(temp[i-1])",
        ".cin(i == 8 ? 1'b0 : temp[i-1])",
    ),
)


def score(output: str, returncode: int, count: int) -> bool:
    if returncode and "CHECK_FAIL " in output:
        return True
    if (
        not returncode
        and f"PASS {count}" in output.splitlines()
        and "CHECK_FAIL " not in output
    ):
        return False
    raise RuntimeError(f"unexpected simulator exit {returncode}: {output[-500:]}")
