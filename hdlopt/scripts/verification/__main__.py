"""Run with python -m hdlopt.scripts.verification [--width N] [--top NAME]."""

import argparse
import json
import os
import shlex
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from .metrics import report
from .mutations import FAULTS, Fault, score
from .stimulus import TIERS, bins, seed, vectors

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ADDERS = ("full_adder", "half_adder")
SUITES = {
    "alu": ("alu", ()),
    "booth_multiplier": ("booth", ("booth_substep",)),
    "carry_save_adder": ("compressor", ADDERS),
    "csa_16bit": ("chain", ("csa", "xor2", *ADDERS)),
}


def invoke(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    options = {}
    if os.name == "nt":
        info = subprocess.STARTUPINFO()
        info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        info.wShowWindow = subprocess.SW_HIDE
        options.update(startupinfo=info, creationflags=subprocess.CREATE_NO_WINDOW)
    return subprocess.run(
        args,
        cwd=cwd,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=900,
        **options,
    )


def execute(args: list[str], cwd: Path) -> str:
    run = invoke(args, cwd)
    if run.returncode:
        raise RuntimeError(run.stdout[-3000:])
    return run.stdout


def compile_suite(d: Path, top: str, n: int, fault: Fault | None = None) -> int:
    checker, deps = SUITES[top]
    sources = [name + ".v" for name in (top, *deps)]
    for file in sources:
        shutil.copy(ROOT / "src" / file, d)
    shutil.copy(HERE / "tb.sv", d)
    shutil.copy(HERE / (checker + ".svh"), d / "checker.svh")
    if fault:
        fault.inject(d)
    points = bins(top, n)
    labels = [f"bin_{i}: cover ( {expr} );" for i, expr in enumerate(points)]
    if top == "alu":
        labels.append("previous = {28'b0,dut.opcode};")
    (d / "bins.svh").write_text(
        "\n".join(labels).replace("dut.", "$root.tb.dut.") + "\n"
    )
    flags = [f"-DWIDTH={n}", f"-DDUT={top}", f"-D{checker.upper()}", "tb.sv", *sources]
    instrumentation = [
        "--trace",
        "--coverage-line",
        "--coverage-toggle",
        "--coverage-user",
    ]
    if fault:
        flags.insert(0, "-DMUTATION")
        # Allow the deliberate bad select to elaborate. Compilation is never a kill.
        instrumentation = ["-Wno-SELRANGE"] if "X[N]" in fault.replacement else []
    execute(["iverilog", "-g2012", "-s", "tb", "-o", "sim.vvp", *flags], d)
    execute(
        [
            "verilator",
            "--binary",
            *instrumentation,
            "-j",
            "6",
            "--top-module",
            "tb",
            "--assert",
            *flags,
        ],
        d,
    )
    return len(points)


SIMULATORS = {"iverilog": ["vvp", "sim.vvp"], "verilator": ["obj_dir/Vtb"]}


def write_vectors(d: Path, top: str, n: int, profile: str) -> int:
    data = list(vectors(top, n, profile))
    (d / "vectors.txt").write_text("".join("%x %x %x %x %x\n" % v for v in data))
    return len(data)


def evaluate_fault(fault: Fault) -> dict:
    results = {}
    with TemporaryDirectory(prefix="hdlopt_mut_") as tmp:
        directory = Path(tmp)
        compile_suite(directory, fault.top, 16, fault)
        for tier in TIERS:
            count = write_vectors(directory, fault.top, 16, tier)
            killed = {}
            for name, cmd in SIMULATORS.items():
                result = invoke(cmd, directory)
                killed[name] = score(result.stdout, result.returncode, count)
            results[tier] = dict(
                vectors=count, killed=killed, agreement=len(set(killed.values())) == 1
            )
    return dict(
        name=fault.name, top=fault.top, width=16, module=fault.module, results=results
    )


def measure(top: str, n: int, repeat: int, profiles: tuple[str, ...]) -> list[dict]:
    rows = []
    with TemporaryDirectory(prefix="hdlopt_cov_") as tmp:
        d = Path(tmp)
        size = compile_suite(d, top, n)
        for profile in profiles:
            count = write_vectors(d, top, n, profile)
            for _ in range(repeat):
                for cmd in SIMULATORS.values():
                    output = execute(cmd, d)
                    if f"PASS {count}" not in output.splitlines():
                        raise ValueError(output[-500:])
                rows.append(
                    dict(
                        top=top,
                        width=n,
                        profile=profile,
                        vectors=count,
                        seed=(
                            None
                            if profile in ("baseline", "smoke")
                            else seed(
                                top, n, "closure" if profile == "closure" else "uniform"
                            )
                        ),
                        mismatches={"iverilog": 0, "verilator": 0},
                        **report(d, size),
                    )
                )
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--top", choices=SUITES)
    parser.add_argument("--width", type=int, default=8)
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument(
        "--tiers",
        action="store_true",
        help="Four benchmark profiles, fixed DUT only at width 16",
    )
    parser.add_argument(
        "--mutations", action="store_true", help="Run 16-bit fault suite only"
    )
    args = parser.parse_args()
    if not 2 <= args.width <= 32 or args.repeat < 1:
        parser.error("width must be 2..32 and repeat positive")
    if os.name == "nt":
        root = "/mnt/" + ROOT.drive[0].lower() + ROOT.as_posix()[2:]
        command = shlex.join(
            [
                "python3",
                "-B",
                "-m",
                __package__,
                "--width",
                str(args.width),
                "--repeat",
                str(args.repeat),
                *(["--mutations"] if args.mutations else []),
                *(["--tiers"] if args.tiers else []),
                *(["--top", args.top] if args.top else []),
            ]
        )
        print(
            execute(
                ["wsl", "-e", "bash", "-lc", f"cd {shlex.quote(root)} && {command}"],
                ROOT,
            ).strip()
        )
        return
    versions = {
        tool: execute([tool, flag], HERE).splitlines()[0]
        for tool, flag in (("verilator", "--version"), ("iverilog", "-V"))
    }
    if args.mutations:
        faults = [
            evaluate_fault(f) for f in FAULTS if not args.top or f.top == args.top
        ]
        print(json.dumps(dict(versions=versions, mutations=faults)))
        return
    rows = []
    profiles = TIERS if args.tiers else ("baseline", "closure")
    for top in [args.top] if args.top else SUITES:
        if args.tiers and top == "csa_16bit" and args.width != 16:
            if args.top:
                parser.error("csa_16bit requires --width 16")
            continue
        rows.extend(
            measure(
                top, 16 if top == "csa_16bit" else args.width, args.repeat, profiles
            )
        )
    print(json.dumps(dict(versions=versions, results=rows), indent=2))


if __name__ == "__main__":
    main()
