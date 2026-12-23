"""Offline unit checks and full simulator parity at the pilot widths."""

from datetime import datetime
from hashlib import sha256
import json
import sys
from pathlib import Path

import pytest

from hdlopt.scripts.verification.mutations import FAULTS, score
from hdlopt.scripts.verification.stimulus import TIERS, vectors
from benchmarks import run_coverage_benchmark as bench

from hdlopt.scripts.verification.__main__ import ROOT, SUITES, execute
from hdlopt.scripts.verification.metrics import (
    counters,
    directions,
    elaboration,
    report,
)


def test_filters(tmp_path: Path) -> None:
    def point(scope: str, kind: str) -> str:
        return (
            f"C '\x01f\x02foo.v\x01h\x02{scope}\x01page\x02v_{kind}/foo\x01o\x02a' 1\n"
        )

    path = tmp_path / "coverage.dat"
    path.write_text(
        "".join(
            point(h, k)
            for h in ("tb", "tb.dut_fake", "tb.dut.monitor", "tb.dut.unit")
            for k in ("toggle", "line", "branch")
        )
    )
    assert counters(path) == ({}, {("foo", "a"): True}, [True, True])


def test_direction_aliases(tmp_path: Path) -> None:
    path = tmp_path / "dut.vcd"
    path.write_text("""$scope module tb $end
$var wire 1 ! wrapper $end
$scope module dut $end
$var wire 2 # x [1:0] $end
$var wire 2 # y [1:0] $end
$enddefinitions $end
bx #
b00 #
b11 #
b10 #
""")
    assert directions(path) == {
        ("tb.dut", f"{name}[{i}]"): 3 if i == 0 else 1
        for name in "xy"
        for i in range(2)
    }


def test_tied_input(tmp_path: Path) -> None:
    path = tmp_path / "sim.vvp"
    path.write_text(
        'S_0 .scope module, "dut" "compressor" 1 1;\n'
        'L_0 .functor BUFT 1, C4<0>, C4<0>, C4<0>, C4<0>;\nv_1 .net "cin", 0 0, L_0;\n'
        'v_2 .net "a", 0 0, v_3;\n'
    )
    assert elaboration(path)[1] == {("dut", "cin"): "0"}


def test_rail_denominator_and_disagreement(tmp_path: Path) -> None:
    (tmp_path / "sim.vvp").write_text(
        'S_0 .scope module, "tb" "tb" 1 1;\n'
        'S_1 .scope module, "dut" "compressor" 1 1, S_0;\n'
        'v_1 .net "cin", 0 0, C4<0>;\n'
    )
    (tmp_path / "coverage.dat").write_text(
        "C '\x01f\x02compressor.v\x01h\x02tb.dut\x01page\x02v_toggle/compressor\x01o\x02cin' 0\n"
    )
    trace = (
        "$scope module tb $end\n$scope module dut $end\n$var wire 1 ! cin $end\n0!\n"
    )
    for name in ("dut.vcd", "verilator.vcd"):
        (tmp_path / name).write_text(trace)
    row = report(tmp_path, 0)
    assert row["missing"] == {"tb.dut.cin": "tied 0"}
    assert row["directional"] == {"hits": 0, "total": 2, "percent": 0}
    (tmp_path / "dut.vcd").write_text(trace + "1!\n")
    with pytest.raises(ValueError, match="VCD parity failure"):
        report(tmp_path, 0)


@pytest.fixture(scope="module")
def pilot() -> list[dict]:
    output = execute(
        [sys.executable, "-B", "-m", "hdlopt.scripts.verification", "--repeat", "2"],
        ROOT,
    )
    report = json.loads(output)
    assert "5.032" in report["versions"]["verilator"]
    assert "12.0" in report["versions"]["iverilog"]
    return report["results"]


@pytest.mark.parametrize("top", SUITES)
def test_closure(top: str, pilot: list[dict]) -> None:
    smoke, again, full, repeat = [r for r in pilot if r["top"] == top]
    assert smoke == again and full == repeat
    assert (smoke["profile"], full["profile"]) == ("baseline", "closure")
    for row in (smoke, full):
        assert row["mismatches"] == {"iverilog": 0, "verilator": 0}
        assert (
            row["directional"]["hits"] == row["rising"]["hits"] + row["falling"]["hits"]
        )
    for key in ("functional", "directional", "native"):
        assert smoke[key]["total"] == full[key]["total"]
        assert smoke[key]["hits"] < full[key]["hits"] == full[key]["total"]
    assert full["lines"]["hits"] == full["lines"]["total"]
    assert not full["missing"]


def test_source_drift(monkeypatch: pytest.MonkeyPatch) -> None:
    snapshots = iter([{"digest": "before"}, {"digest": "after"}])
    monkeypatch.setattr(bench, "snapshot", lambda: next(snapshots))
    monkeypatch.setattr(bench, "simulate", lambda quick: ({}, [], []))
    with pytest.raises(RuntimeError, match="source changed"):
        bench.collect(False)


def test_quick(tmp_path: Path) -> None:
    paths = [
        ROOT / name
        for name in ("README.md", "BENCHMARKS.md", "benchmarks/coverage_results.json")
    ]

    def state() -> list:
        return [
            (p.stat().st_mtime_ns, p.read_bytes()) if p.exists() else None
            for p in paths
        ]

    before = state()
    execute(
        [
            sys.executable,
            "-B",
            str(ROOT / "benchmarks/run_coverage_benchmark.py"),
            "--quick",
            "--output-dir",
            str(tmp_path),
        ],
        tmp_path,
    )
    assert before == state()
    data = json.loads((tmp_path / "benchmarks/coverage_results.json").read_text())
    assert data["quick"] and data["configurations"] == 1
    assert [r["profile"] for r in data["results"]] == list(bench.TIERS)
    assert all(r["vcd_parity"] for r in data["results"])
    assert (tmp_path / "BENCHMARKS.md").read_bytes() == (
        tmp_path / "README.md"
    ).read_bytes()


def test_frozen_manifest() -> None:
    data = json.loads((ROOT / "benchmarks/coverage_results.json").read_text())
    assert not data["quick"]
    assert len(data["rtl_files_sha256"]) == 9
    assert data["source_files_sha256"] == {
        **data["rtl_files_sha256"],
        **data["harness_files_sha256"],
    }
    manifest = {k: data[k] for k in ("rtl_files_sha256", "harness_files_sha256")}
    harness = {
        p.relative_to(ROOT).as_posix()
        for p in (ROOT / "hdlopt/scripts/verification").rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    }
    assert set(data["harness_files_sha256"]) == harness | {
        "benchmarks/run_coverage_benchmark.py"
    }
    for entries in manifest.values():
        for path, digest in entries.items():
            assert sha256((ROOT / path).read_bytes()).hexdigest() == digest
    payload = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
    assert sha256(payload).hexdigest() == data["source_manifest_sha256"]
    start = datetime.fromisoformat(data["started_at_utc"])
    assert datetime.fromisoformat(data["latest_source_mtime_utc"]) <= start
    assert start <= datetime.fromisoformat(data["completed_at_utc"])


def test_frozen_tables() -> None:
    data = json.loads((ROOT / "benchmarks/coverage_results.json").read_text())
    rows = data["results"]
    assert len(rows) == 40 and data["configurations"] == 10
    assert {(r["top"], r["width"], r["profile"]) for r in rows} == {
        (top, n, t)
        for top in SUITES
        for n in (8, 16, 32)
        if top != "csa_16bit" or n == 16
        for t in TIERS
    }
    for row in rows:
        assert row["vcd_parity"] and not any(row["mismatches"].values())
        assert "unreachable_or_constant_bits" in row
        if row["profile"] in ("smoke", "random_64"):
            assert row["vectors"] == (3 if row["profile"] == "smoke" else 64)
        for field in ("hits", "total"):
            assert (
                row["directional"][field]
                == row["rising"][field] + row["falling"][field]
            )
    assert data["totals"] == bench.totals(rows)
    for total in data["totals"]:
        group = [r for r in rows if r["profile"] == total["profile"]]
        assert total["vectors"] == sum(r["vectors"] for r in group)
        for k in bench.METRICS:
            for field in ("hits", "total"):
                assert total[k][field] == sum(r[k][field] for r in group)
    md = (ROOT / "BENCHMARKS.md").read_bytes().rstrip(b"\r\n")
    readme = (ROOT / "README.md").read_bytes()
    a, b = bench.START.encode(), bench.END.encode()
    assert readme.count(a) == readme.count(b) == 1
    assert readme[readme.index(a) : readme.index(b) + len(b)] == md
    text = md.decode().replace("\r\n", "\n")
    assert text == bench.render(data)
    expected = []
    for r in rows + data["totals"]:
        cells = [r["top"], str(r["width"]), r["profile"], str(r["vectors"])]
        for k in ("functional", "rising", "falling", "directional", "native", "lines"):
            hits, points = r[k]["hits"], r[k]["total"]
            assert 0 <= hits <= points
            pct = round(100 * hits / points, 2) if points else None
            assert r[k]["percent"] == pct
            suffix = "N/A" if pct is None else f"{pct:.2f}%"
            cells.append(f"{hits}/{points} ({suffix})")
        expected.append("| " + " | ".join(cells + ["0/0", "yes"]) + " |")
    table = text.split("### Single-fault")[0]
    assert [line for line in table.splitlines() if line.startswith("| ")][
        1:
    ] == expected


def test_budgets_and_streams() -> None:
    data = json.loads((ROOT / "benchmarks/coverage_results.json").read_text())
    streams = set()
    assert bench.TIERS == TIERS
    for row in data["results"]:
        top, n, tier = row["top"], row["width"], row["profile"]
        assert row["vectors"] == sum(1 for _ in vectors(top, n, tier))
        if tier == "equal_budget_random":
            random = list(vectors(top, n, tier))
            assert random[:64] == list(vectors(top, n, "random_64"))
            assert len(random) == len(list(vectors(top, n, "closure")))
            streams.add(row["seed"])
    assert len(streams) == 10


def test_mutation_scoring() -> None:
    assert score("CHECK_FAIL ALU vector 2", 1, 3)
    assert not score("PASS 3", 0, 3)
    for output, code in [
        ("fatal simulator error", 1),
        ("PASS 2", 0),
        ("CHECK_FAIL unexpected", 0),
    ]:
        with pytest.raises(RuntimeError):
            score(output, code, 3)


def test_mutant_tables() -> None:
    data = json.loads((ROOT / "benchmarks/coverage_results.json").read_text())
    mutants = data["mutations"]
    assert len(mutants) == len(FAULTS) == 12
    assert {m["top"] for m in mutants} == set(SUITES)
    budgets = {
        (r["top"], r["profile"]): r["vectors"]
        for r in data["results"]
        if r["width"] == 16
    }
    expected = []
    for f, m in zip(FAULTS, mutants, strict=True):
        assert (m["name"], m["top"], m["width"], m["module"]) == (
            f.name,
            f.top,
            16,
            f.module,
        )
        cells = [f.top, f.name]
        for tier in TIERS:
            result = m["results"][tier]
            v, i = (result["killed"][key] for key in ("verilator", "iverilog"))
            assert result["vectors"] == budgets[f.top, tier]
            assert result["agreement"] and v == i
            if tier == "closure":
                assert v and i
            cells.append(("K" if v else "S") + "/" + ("K" if i else "S"))
        expected.append("| " + " | ".join(cells) + " |")
    kills = []
    agreements = []
    for tier in TIERS:
        runs = [m["results"][tier]["killed"] for m in mutants]
        a = sum(r["verilator"] == r["iverilog"] for r in runs)
        v = sum(r["verilator"] for r in runs)
        i = sum(r["iverilog"] for r in runs)
        assert data["mutation_totals"][tier] == dict(
            total=12, agreement=a, verilator=v, iverilog=i
        )
        kills.append(f"{v}/12 / {i}/12")
        agreements.append(f"{a}/12")
    expected.extend(
        [
            "| Total | Kills | " + " | ".join(kills) + " |",
            "| Total | Agreement | " + " | ".join(agreements) + " |",
        ]
    )
    section = (ROOT / "BENCHMARKS.md").read_text().split("### Single-fault")[1]
    assert [line for line in section.splitlines() if line.startswith("| ")][
        1:
    ] == expected
