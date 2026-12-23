"""Deterministic inputs and labelled DUT observations."""

from hashlib import sha256
from itertools import product
from random import Random
from collections.abc import Iterator

Vector = tuple[int, int, int, int, int]


TIERS = ("smoke", "random_64", "equal_budget_random", "closure")


def seed(top: str, n: int, stream: str) -> int:
    key = f"hdlopt/{top}/{n}/{stream}".encode()
    return int.from_bytes(sha256(key).digest()[:8], "big")


def vectors(top: str, n: int, profile: str) -> Iterator[Vector]:
    if profile in ("random_64", "equal_budget_random"):
        # The 64-vector tier is the prefix of the equal-budget stream.
        count = (
            64 if profile == "random_64" else sum(1 for _ in vectors(top, n, "closure"))
        )
        rng = Random(seed(top, n, "uniform"))
        for _ in range(count):
            yield (
                rng.getrandbits(n),
                rng.getrandbits(n),
                rng.getrandbits(n),
                rng.randrange(16),
                rng.randrange(8),
            )
        return
    if profile not in ("smoke", "baseline", "closure"):
        raise ValueError(profile)
    yield (0, 0, 0, 0, 0)
    yield (1, 1, 0, 0, 0)
    yield (1, 0, 1, 1, int(top == "csa_16bit"))
    if profile != "closure":
        return
    mask = (1 << n) - 1
    low = 1 << (n - 1)
    alt = sum(1 << i for i in range(0, n, 2))
    corners = [0, mask, low, low - 1, 1, alt, mask ^ alt]
    walking = [x for i in range(n) for x in (1 << i, mask ^ (1 << i))]
    if top == "alu":
        for op, other in product(range(16), repeat=2):
            yield (0, 0, 0, op, 0)
            yield (mask, mask, 0, other, 7)
        for op in range(16):
            for a, b in product(corners + walking, corners):
                yield (a, b, 0, op, b % 8)
        for s in range(8):
            yield (low, 1, 0, 6, s)
    elif top == "booth_multiplier":
        for a, b in product(corners + walking, corners):
            yield (a, b, 0, 0, 0)
        if n <= 6:
            for a, b in product(range(1 << n), repeat=2):
                yield (a, b, 0, 0, 0)
    else:
        for x in [0, 7, 0, *range(8)]:
            yield (
                mask if x & 4 else 0,
                mask if x & 2 else 0,
                mask if x & 1 else 0,
                0,
                x & 1,
            )
        for a in walking:
            yield (a, a, 0, 0, 0)
            yield (a, a >> 1, a & 1, 0, 0)
    rng = Random(seed(top, n, "closure"))
    for _ in range(512):
        yield (
            rng.getrandbits(n),
            rng.getrandbits(n),
            rng.getrandbits(n),
            rng.randrange(16),
            rng.randrange(8),
        )
    yield (0, 0, 0, 0, 0)


def bins(top: str, n: int) -> list[str]:
    conditions = []
    if top == "alu":
        conditions.extend(f"dut.opcode == {i}" for i in range(16))
        conditions.extend(
            f"previous == {i} && dut.opcode == {j}"
            for i, j in product(range(16), repeat=2)
        )
        conditions.extend(
            f"dut.{flag} == {v}"
            for flag in ("zero", "sign", "carry", "overflow")
            for v in range(2)
        )
    elif top == "booth_multiplier":
        # Adjacent radix-2 pairs overlap. Include the implicit low zero.
        for i in range(n):
            for x in range(2 if i == 0 else 4):
                pair = f"dut.X[{i}:{i - 1}]" if i else "dut.X[0]"
                conditions.append(f"{pair} == {x}")
            if i >= 2:
                conditions.extend(f"dut.X[{i}:{i - 2}] == {x}" for x in range(8))
        edge = [0, 1, (1 << n) - 1, 1 << (n - 1), (1 << (n - 1)) - 1]
        conditions.extend(
            f"dut.X == {n}'d{x} && dut.Y == {n}'d{y}"
            for x, y in product(sorted(set(edge)), repeat=2)
        )
    else:
        for i in range(n):
            if top == "csa_16bit":
                cell = f"dut.csa_gen[{i}].csa_inst" if i else "dut.csa_inst0"
                inputs = f"{cell}.j,{cell}.b,{cell}.cin"
            else:
                inputs = f"dut.a[{i}],dut.b[{i}],dut.c[{i}]"
            conditions.extend(f"{{{inputs}}} == {x}" for x in range(8))
    return conditions
