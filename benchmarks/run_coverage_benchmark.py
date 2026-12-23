"""Rebuild the arithmetic coverage report from local simulators only."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))


START = "<!-- hdlopt-coverage-benchmark:start -->"
END = "<!-- hdlopt-coverage-benchmark:end -->"
TIERS = ("smoke", "random_64", "equal_budget_random", "closure")
METRICS = ("functional", "rising", "falling", "directional", "native", "lines")
SIMS = ("verilator", "iverilog")


def stamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def snapshot() -> dict:
    """Hash raw bytes. Keep modification times separate from the portable digest."""
    from hdlopt.scripts.verification.__main__ import SUITES

    rtl = {
        ROOT / "src" / (name + ".v")
        for top, (_, deps) in SUITES.items()
        for name in (top, *deps)
    }
    harness = {
        p
        for p in (ROOT / "hdlopt/scripts/verification").rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    }
    harness.add(Path(__file__).resolve())
    times = {}

    def hashes(paths: set[Path]) -> dict:
        result = {}
        for path in sorted(paths):
            key = path.relative_to(ROOT).as_posix()
            times[key] = path.stat().st_mtime_ns
            result[key] = sha256(path.read_bytes()).hexdigest()
        return result

    sources = dict(rtl_files_sha256=hashes(rtl), harness_files_sha256=hashes(harness))
    canonical = json.dumps(sources, sort_keys=True, separators=(",", ":")).encode()
    return dict(
        **sources,
        source_files_sha256={
            **sources["rtl_files_sha256"],
            **sources["harness_files_sha256"],
        },
        source_manifest_sha256=sha256(canonical).hexdigest(),
        source_mtime_ns=times,
        latest_source_mtime_utc=datetime.fromtimestamp(
            max(times.values()) / 1e9, timezone.utc
        ).isoformat(),
    )


def simulate(quick: bool) -> tuple[dict, list[dict], list[dict]]:
    from hdlopt.scripts.verification.__main__ import SUITES, execute

    versions = {}
    rows = []
    for width in (8,) if quick else (8, 16, 32):
        command = [
            sys.executable,
            "-B",
            "-m",
            "hdlopt.scripts.verification",
            "--tiers",
            "--width",
            str(width),
        ]
        if quick:
            command.extend(["--top", "alu"])
        batch = json.loads(execute(command, ROOT))
        if versions and batch["versions"] != versions:
            raise RuntimeError("simulator versions changed")
        versions = batch["versions"]
        if "5.032" not in versions["verilator"] or "12.0" not in versions["iverilog"]:
            raise RuntimeError(versions)
        rows.extend(batch["results"])
    expected = [
        (top, n, t)
        for top in SUITES
        for n in (8, 16, 32)
        if (top != "csa_16bit" or n == 16) and (not quick or (top, n) == ("alu", 8))
        for t in TIERS
    ]
    by_key = {(r["top"], r["width"], r["profile"]): r for r in rows}
    if len(rows) != len(expected) or set(by_key) != set(expected):
        raise RuntimeError("incomplete benchmark matrix")
    for top, n, tier in expected:
        if (
            tier == "closure"
            and by_key[top, n, tier]["vectors"]
            != by_key[top, n, "equal_budget_random"]["vectors"]
        ):
            raise RuntimeError("unequal stimulus budgets")
    mutations = []
    if not quick:
        batch = json.loads(
            execute(
                [
                    sys.executable,
                    "-B",
                    "-m",
                    "hdlopt.scripts.verification",
                    "--mutations",
                ],
                ROOT,
            )
        )
        if batch["versions"] != versions:
            raise RuntimeError("mutation simulator versions changed")
        mutations = batch["mutations"]
        if len({m["name"] for m in mutations}) != 12 or len(mutations) != 12:
            raise RuntimeError("incomplete mutation suite")
    return versions, [by_key[key] for key in expected], mutations


def mutation_totals(mutations: list[dict]) -> dict:
    scores = {}
    for tier in TIERS:
        runs = [m["results"][tier]["killed"] for m in mutations]
        scores[tier] = dict(
            total=len(runs),
            agreement=sum(r["verilator"] == r["iverilog"] for r in runs),
            **{sim: sum(r[sim] for r in runs) for sim in SIMS},
        )
    return scores


def totals(rows: list[dict]) -> list[dict]:
    from hdlopt.scripts.verification.metrics import summary

    aggregate = []
    for tier in TIERS:
        group = [r for r in rows if r["profile"] == tier]
        row = dict(
            top="Total",
            width="-",
            profile=tier,
            vectors=sum(r["vectors"] for r in group),
            vcd_parity=all(r["vcd_parity"] for r in group),
            mismatches={s: sum(r["mismatches"][s] for r in group) for s in SIMS},
        )
        for metric in METRICS:
            row[metric] = summary(
                sum(r[metric]["hits"] for r in group),
                sum(r[metric]["total"] for r in group),
            )
        aggregate.append(row)
    return aggregate


def collect(quick: bool) -> dict:
    before = snapshot()
    start = stamp()
    versions, rows, mutations = simulate(quick)
    try:
        after = snapshot()
    except OSError as exc:
        raise RuntimeError("source unavailable after simulation") from exc
    if before != after:
        raise RuntimeError("source changed during simulation")
    return dict(
        **before,
        started_at_utc=start,
        completed_at_utc=stamp(),
        verilator_version=versions["verilator"],
        iverilog_version=versions["iverilog"],
        quick=quick,
        configurations=len(rows) // len(TIERS),
        mutations=mutations,
        mutation_totals=mutation_totals(mutations),
        results=rows,
        totals=totals(rows),
    )


def cell(point: dict) -> str:
    pct = "N/A" if not point["total"] else f"{point['percent']:.2f}%"
    return f"{point['hits']}/{point['total']} ({pct})"


def render(data: dict) -> str:
    lines = [
        START,
        "## Arithmetic RTL coverage",
        "",
        f"{data['configurations']} configurations with `{data['verilator_version']}` "
        f"and `{data['iverilog_version']}`.",
        "",
        f"Source manifest SHA-256 (`source_manifest_sha256`) `{data['source_manifest_sha256']}`",
        "",
        "Run from the repository root in PowerShell with WSL installed.",
        "",
        "```powershell",
        r"$py = 'C:\Users\uzair\.conda\envs\hdlopt\python.exe'",
        "& $py -B benchmarks/run_coverage_benchmark.py",
        '& $py -B -m pytest -q -o "addopts=" hdlopt/tests',
        "```",
        "",
        "On Linux or WSL run `python3 -B benchmarks/run_coverage_benchmark.py`. "
        "Append `--quick` for an isolated 8-bit ALU run. Full results are in "
        "[coverage_results.json](benchmarks/coverage_results.json).",
        "",
        "Four architectures cover a combinational ALU, a sequential radix-2 signed Booth "
        "multiplier, a single-stage 3:2 carry-save compressor and a hierarchical 16-bit "
        "ripple/carry-chain adder-subtractor. The ALU checker multiplies by shift-and-add.",
        "",
        "Smoke uses three vectors. Each DUT and width has its own uniform PRNG stream. "
        "Random_64 uses its first 64 vectors. Equal_budget_random matches the closure count "
        "for that configuration. Closure uses seeded random + directed corner stimulus "
        "with walking bits, boundary values and 512 random vectors from a separate stream. "
        "The JSON records each seed.",
        "",
        "Vectors are counted once per simulator. Errors are Verilator/Icarus assertion mismatches. "
        "Parity compares both VCD directions for each DUT signal bit, including "
        "hierarchical aliases. "
        "Native Verilator counters merge repeated instances and count either direction. "
        "Lines include branch points. Structural logic with no executable points shows N/A. "
        "Totals sum hits and denominators across configurations.",
        "",
        "| DUT | Bits | Tier | Vectors | Functional | 0->1 | 1->0 | Directional | "
        "Native toggle | Lines | Errors | VCD parity |",
        "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    for row in data["results"] + data["totals"]:
        values = [
            row["top"],
            str(row["width"]),
            row["profile"],
            str(row["vectors"]),
            *(cell(row[k]) for k in METRICS),
            "/".join(str(row["mismatches"][s]) for s in SIMS),
            "yes" if row["vcd_parity"] else "no",
        ]
        lines.append("| " + " | ".join(values) + " |")
    if data["mutations"]:
        lines.extend(
            [
                "",
                "### Single-fault detection at 16 bits",
                "",
                "Each cell gives Verilator/Icarus outcomes. K means a checker assertion fired. "
                "S means all vectors passed. A build failure or unexpected exit aborts the run. "
                "Each fault uses a fresh RTL copy and the same stimulus as its clean DUT.",
                "",
                "| Architecture | Fault | smoke | random_64 | equal_budget_random | closure |",
                "|---|---|---|---|---|---|",
            ]
        )
        for mutation in data["mutations"]:
            cells = [mutation["top"], mutation["name"]]
            for tier in TIERS:
                hits = mutation["results"][tier]["killed"]
                cells.append("/".join("K" if hits[sim] else "S" for sim in SIMS))
            lines.append("| " + " | ".join(cells) + " |")
        for label, fields in (("Kills", SIMS), ("Agreement", ("agreement",))):
            cells = ["Total", label]
            for tier in TIERS:
                scores = data["mutation_totals"][tier]
                cells.append(
                    " / ".join(f"{scores[k]}/{scores['total']}" for k in fields)
                )
            lines.append("| " + " | ".join(cells) + " |")
    lines.extend(
        [
            "",
            "### Legacy RTL repairs relative to the feature commit's parent (HEAD~1)",
            "",
            "Three functional defects were repaired.",
            "",
            "- `alu.v` arithmetic and shift outputs were undriven and flags were fixed. "
            "Subtraction now reports borrow.",
            "- `booth_multiplier.v` had competing drivers, an out-of-range bit index and "
            "insufficient signed width for MIN_INT. The multiplier and substep now "
            "use one sequential datapath and a widened intermediate.",
            "- `csa_16bit.v` had an undersized carry bus and tapped the "
            "penultimate carry. It now returns the final carry.",
            "",
            "One strict-lint defect in `csa.v` used an undeclared implicit scalar net `j`. "
            "The net is now explicit.",
            "",
            "Scope covers open-source RTL functional simulation and bit-level toggle and "
            "line coverage. Physical FPGA board emulation, post-synthesis gate-level SDF "
            "timing and commercial SystemVerilog SVA/UVM licenses are outside scope. "
            "Coverage refers to the defined points and faults only.",
            END,
        ]
    )
    return "\n".join(lines)


def publish(data: dict, destination: Path) -> None:
    path = destination / "README.md"
    old = path.read_bytes() if path.exists() else b""
    newline = b"\r\n" if b"\r\n" in old else b"\n"
    block = render(data).encode().replace(b"\n", newline)
    a, b = START.encode(), END.encode()
    if a in old or b in old:
        if old.count(a) != 1 or old.count(b) != 1 or old.index(a) > old.index(b):
            raise ValueError("invalid README delimiters")
        updated = old[: old.index(a)] + block + old[old.index(b) + len(b) :]
    else:
        updated = old + (newline * 2 if old else b"") + block + newline
    directory = destination / "benchmarks"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "coverage_results.json").write_text(
        json.dumps(data, indent=2) + "\n", encoding="utf-8"
    )
    (destination / "BENCHMARKS.md").write_bytes(block + newline)
    path.write_bytes(updated)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true")
    parser.add_argument(
        "--output-dir", type=Path, help="External quick report directory"
    )
    args = parser.parse_args()
    if args.output_dir and (
        not args.quick or args.output_dir.resolve().is_relative_to(ROOT)
    ):
        parser.error("--output-dir requires --quick and an external directory")
    if args.quick and not args.output_dir:
        with TemporaryDirectory(prefix="hdlopt_quick_") as tmp:
            data = collect(True)
            publish(data, Path(tmp))
    else:
        data = collect(args.quick)
        publish(data, args.output_dir or ROOT)
    print(
        json.dumps(
            {k: data[k] for k in ("configurations", "source_manifest_sha256", "totals")}
        )
    )


if __name__ == "__main__":
    main()
