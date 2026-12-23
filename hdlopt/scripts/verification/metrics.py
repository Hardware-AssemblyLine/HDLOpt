"""Parse Verilator Coverage-3 counters and settled VCD bit directions."""

import re
from collections import defaultdict
from pathlib import Path

Point = tuple[str, str]


def summary(hits: int, total: int) -> dict:
    return dict(
        hits=hits, total=total, percent=round(100 * hits / total, 2) if total else None
    )


def counters(path: Path) -> tuple[dict[str, bool], dict[Point, bool], list[bool]]:
    functional, native, lines = {}, {}, []
    for line in path.read_text().splitlines():
        if not line.startswith("C '"):
            continue
        record, count = line[3:].rsplit("' ", 1)
        fields = dict(item.split("\x02", 1) for item in record.split("\x01") if item)
        scope, name = fields["h"], fields["o"]
        kind, module = fields["page"].split("/", 1)
        hit = int(count) > 0
        if scope != "tb.dut" and not scope.startswith("tb.dut."):
            continue
        if (
            kind == "v_user"
            and fields["f"] == "bins.svh"
            and scope == "tb.dut.monitor." + name
        ):
            functional[name] = hit
        elif fields["f"].endswith(".v") and not scope.startswith("tb.dut.monitor"):
            if kind == "v_toggle":
                # Coverage-3 collapses repeated instances (even truncating
                # hierarchy names). Each design uses one width per module.
                key = (module.split("__")[0], name)
                if key in native:
                    raise ValueError(f"ambiguous native point {key}")
                native[key] = hit
            elif kind in ("v_line", "v_branch"):
                lines.append(hit)
    return functional, native, lines


def elaboration(path: Path) -> tuple[dict[str, str], dict[Point, str]]:
    """Recover module types for generated scopes from Icarus 12 elaboration."""
    scopes, types, rails = {}, {}, {}
    lines = path.read_text().splitlines()
    constants = {}
    for line in lines:
        literal = re.match(r"(\S+) \.functor BUF[TZ] 1, C4<([01])>,", line)
        if literal:
            constants[literal[1]] = literal[2]
    current = ""
    for line in lines:
        match = re.match(r'(\S+) \.scope (module|generate), "([^"]+)" "([^"]+)"', line)
        if match:
            key, kind, name, module = match.groups()
            parent = line.rstrip(";").split(", ")[-1]
            scopes[key] = scopes[parent] + "." + name if parent in scopes else name
            if kind == "module":
                types[scopes[key]] = module
            current = scopes[key]
        # Only classify direct constant drivers, never infer ties from inactivity.
        net = re.search(r'\.net "([^"]+)", 0 0, (\S+);', line)
        if net:
            driver = net[2]
            if driver in ("C4<0>", "C4<1>"):
                rails[current, net[1]] = driver[3]
            elif driver in constants:
                rails[current, net[1]] = constants[driver]
    return types, rails


def directions(path: Path) -> dict[Point, int]:
    """1 = rose, 2 = fell. Do not count X/Z or initialization as edges."""
    scope = []
    names = defaultdict(list)
    width, last, masks = {}, {}, {}
    with path.open() as stream:
        for raw in stream:
            line = raw.strip()
            if line.startswith("$scope "):
                scope.append(line.split()[2])
            elif line.startswith("$upscope"):
                scope.pop()
            elif line.startswith("$var ") and scope[:2] == ["tb", "dut"]:
                _, kind, size, code, name, *rest = line.split()
                if kind == "parameter" or scope[2:3] == ["monitor"]:
                    continue
                width[code] = int(size)
                names[code].append((".".join(scope), name))
                masks[code] = [0] * int(size)
            elif line and line[0] in "01xzBb":
                if line[0] in "Bb":
                    value, code = line[1:].split()
                else:
                    value, code = line[0], line[1:]
                if code not in names:
                    continue
                pad = value[0] if value[0] in "xz" else "0"
                bits = value.rjust(width[code], pad)[::-1]
                if code in last:
                    for i, (a, b) in enumerate(zip(last[code], bits)):
                        if a == "0" and b == "1":
                            masks[code][i] |= 1
                        elif a == "1" and b == "0":
                            masks[code][i] |= 2
                last[code] = bits
    return {
        (scope, name if width[code] == 1 else f"{name}[{i}]"): mask
        for code, aliases in names.items()
        for scope, name in aliases
        for i, mask in enumerate(masks[code])
    }


def report(d: Path, size: int) -> dict:
    functional, native, lines = counters(d / "coverage.dat")
    if set(functional) != {f"bin_{i}" for i in range(size)} or not native:
        raise ValueError("incomplete Verilator instrumentation")
    iv = directions(d / "dut.vcd")
    vl = directions(d / "verilator.vcd")
    # Icarus distinguishes parameters, which Verilator emits as wires.
    differences = [key for key in iv if iv[key] != vl.get(key)]
    if not iv or differences:
        raise ValueError(f"VCD parity failure: {differences[:8]}")
    types, rails = elaboration(d / "sim.vvp")
    grouped = defaultdict(bool)
    for (scope, bit), mask in iv.items():
        grouped[types[scope], bit] |= bool(mask)
    if native != grouped:
        raise ValueError(
            f"native parity failure: {list(native.items() ^ grouped.items())[:12]}"
        )
    missing = {
        f"{s}.{b}": (
            "tied " + rails[s, b] if (s, b) in rails else ("both", "fall", "rise")[m]
        )
        for (s, b), m in iv.items()
        if m != 3
    }
    return dict(
        unreachable_or_constant_bits={
            name: reason
            for name, reason in missing.items()
            if reason.startswith("tied ")
        },
        vcd_parity=True,
        functional=summary(sum(functional.values()), size),
        rising=summary(sum(bool(m & 1) for m in iv.values()), len(iv)),
        falling=summary(sum(bool(m & 2) for m in iv.values()), len(iv)),
        native=summary(sum(native.values()), len(native)),
        directional=summary(sum(m.bit_count() for m in iv.values()), 2 * len(iv)),
        lines=summary(sum(lines), len(lines)),
        missing=missing,
    )
