<!-- hdlopt-coverage-benchmark:start -->
## Arithmetic RTL coverage

10 configurations with `Verilator 5.032 2025-01-01 rev (Debian 5.032-1)` and `Icarus Verilog version 12.0 (stable) ()`.

Source manifest SHA-256 (`source_manifest_sha256`) `45b15c63a2a5860983da3f43f08d6aeb2e9cafbed7ccdb32bc1c06e1b351949b`

Run from the repository root in PowerShell with WSL installed.

```powershell
$py = 'C:\Users\uzair\.conda\envs\hdlopt\python.exe'
& $py -B benchmarks/run_coverage_benchmark.py
& $py -B -m pytest -q -o "addopts=" hdlopt/tests
```

On Linux or WSL run `python3 -B benchmarks/run_coverage_benchmark.py`. Append `--quick` for an isolated 8-bit ALU run. Full results are in [coverage_results.json](benchmarks/coverage_results.json).

Four architectures cover a combinational ALU, a sequential radix-2 signed Booth multiplier, a single-stage 3:2 carry-save compressor and a hierarchical 16-bit ripple/carry-chain adder-subtractor. The ALU checker multiplies by shift-and-add.

Smoke uses three vectors. Each DUT and width has its own uniform PRNG stream. Random_64 uses its first 64 vectors. Equal_budget_random matches the closure count for that configuration. Closure uses seeded random + directed corner stimulus with walking bits, boundary values and 512 random vectors from a separate stream. The JSON records each seed.

Vectors are counted once per simulator. Errors are Verilator/Icarus assertion mismatches. Parity compares both VCD directions for each DUT signal bit, including hierarchical aliases. Native Verilator counters merge repeated instances and count either direction. Lines include branch points. Structural logic with no executable points shows N/A. Totals sum hits and denominators across configurations.

| DUT | Bits | Tier | Vectors | Functional | 0->1 | 1->0 | Directional | Native toggle | Lines | Errors | VCD parity |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| alu | 8 | smoke | 3 | 9/280 (3.21%) | 5/51 (9.80%) | 3/51 (5.88%) | 8/102 (7.84%) | 6/51 (11.76%) | 3/13 (23.08%) | 0/0 | yes |
| alu | 8 | random_64 | 64 | 87/280 (31.07%) | 47/51 (92.16%) | 47/51 (92.16%) | 94/102 (92.16%) | 47/51 (92.16%) | 13/13 (100.00%) | 0/0 | yes |
| alu | 8 | equal_budget_random | 3612 | 280/280 (100.00%) | 51/51 (100.00%) | 51/51 (100.00%) | 102/102 (100.00%) | 51/51 (100.00%) | 13/13 (100.00%) | 0/0 | yes |
| alu | 8 | closure | 3612 | 280/280 (100.00%) | 51/51 (100.00%) | 51/51 (100.00%) | 102/102 (100.00%) | 51/51 (100.00%) | 13/13 (100.00%) | 0/0 | yes |
| alu | 16 | smoke | 3 | 9/280 (3.21%) | 5/91 (5.49%) | 3/91 (3.30%) | 8/182 (4.40%) | 6/91 (6.59%) | 3/13 (23.08%) | 0/0 | yes |
| alu | 16 | random_64 | 64 | 78/280 (27.86%) | 87/91 (95.60%) | 87/91 (95.60%) | 174/182 (95.60%) | 87/91 (95.60%) | 12/13 (92.31%) | 0/0 | yes |
| alu | 16 | equal_budget_random | 5404 | 280/280 (100.00%) | 91/91 (100.00%) | 91/91 (100.00%) | 182/182 (100.00%) | 91/91 (100.00%) | 13/13 (100.00%) | 0/0 | yes |
| alu | 16 | closure | 5404 | 280/280 (100.00%) | 91/91 (100.00%) | 91/91 (100.00%) | 182/182 (100.00%) | 91/91 (100.00%) | 13/13 (100.00%) | 0/0 | yes |
| alu | 32 | smoke | 3 | 9/280 (3.21%) | 5/171 (2.92%) | 3/171 (1.75%) | 8/342 (2.34%) | 6/171 (3.51%) | 3/13 (23.08%) | 0/0 | yes |
| alu | 32 | random_64 | 64 | 76/280 (27.14%) | 132/171 (77.19%) | 132/171 (77.19%) | 264/342 (77.19%) | 132/171 (77.19%) | 12/13 (92.31%) | 0/0 | yes |
| alu | 32 | equal_budget_random | 8988 | 280/280 (100.00%) | 171/171 (100.00%) | 171/171 (100.00%) | 342/342 (100.00%) | 171/171 (100.00%) | 13/13 (100.00%) | 0/0 | yes |
| alu | 32 | closure | 8988 | 280/280 (100.00%) | 171/171 (100.00%) | 171/171 (100.00%) | 342/342 (100.00%) | 171/171 (100.00%) | 13/13 (100.00%) | 0/0 | yes |
| booth_multiplier | 8 | smoke | 3 | 20/103 (19.42%) | 89/117 (76.07%) | 88/117 (75.21%) | 177/234 (75.64%) | 89/117 (76.07%) | 10/10 (100.00%) | 0/0 | yes |
| booth_multiplier | 8 | random_64 | 64 | 78/103 (75.73%) | 117/117 (100.00%) | 117/117 (100.00%) | 234/234 (100.00%) | 117/117 (100.00%) | 10/10 (100.00%) | 0/0 | yes |
| booth_multiplier | 8 | equal_budget_random | 677 | 79/103 (76.70%) | 117/117 (100.00%) | 117/117 (100.00%) | 234/234 (100.00%) | 117/117 (100.00%) | 10/10 (100.00%) | 0/0 | yes |
| booth_multiplier | 8 | closure | 677 | 103/103 (100.00%) | 117/117 (100.00%) | 117/117 (100.00%) | 234/234 (100.00%) | 117/117 (100.00%) | 10/10 (100.00%) | 0/0 | yes |
| booth_multiplier | 16 | smoke | 3 | 36/199 (18.09%) | 162/222 (72.97%) | 161/222 (72.52%) | 323/444 (72.75%) | 162/222 (72.97%) | 10/10 (100.00%) | 0/0 | yes |
| booth_multiplier | 16 | random_64 | 64 | 174/199 (87.44%) | 222/222 (100.00%) | 222/222 (100.00%) | 444/444 (100.00%) | 222/222 (100.00%) | 10/10 (100.00%) | 0/0 | yes |
| booth_multiplier | 16 | equal_budget_random | 789 | 174/199 (87.44%) | 222/222 (100.00%) | 222/222 (100.00%) | 444/444 (100.00%) | 222/222 (100.00%) | 10/10 (100.00%) | 0/0 | yes |
| booth_multiplier | 16 | closure | 789 | 199/199 (100.00%) | 222/222 (100.00%) | 222/222 (100.00%) | 444/444 (100.00%) | 222/222 (100.00%) | 10/10 (100.00%) | 0/0 | yes |
| booth_multiplier | 32 | smoke | 3 | 68/391 (17.39%) | 307/431 (71.23%) | 306/431 (71.00%) | 613/862 (71.11%) | 307/431 (71.23%) | 10/10 (100.00%) | 0/0 | yes |
| booth_multiplier | 32 | random_64 | 64 | 366/391 (93.61%) | 431/431 (100.00%) | 431/431 (100.00%) | 862/862 (100.00%) | 431/431 (100.00%) | 10/10 (100.00%) | 0/0 | yes |
| booth_multiplier | 32 | equal_budget_random | 1013 | 366/391 (93.61%) | 431/431 (100.00%) | 431/431 (100.00%) | 862/862 (100.00%) | 431/431 (100.00%) | 10/10 (100.00%) | 0/0 | yes |
| booth_multiplier | 32 | closure | 1013 | 391/391 (100.00%) | 431/431 (100.00%) | 431/431 (100.00%) | 862/862 (100.00%) | 431/431 (100.00%) | 10/10 (100.00%) | 0/0 | yes |
| carry_save_adder | 8 | smoke | 3 | 10/64 (15.62%) | 18/168 (10.71%) | 5/168 (2.98%) | 23/336 (6.85%) | 15/52 (28.85%) | 0/0 (N/A) | 0/0 | yes |
| carry_save_adder | 8 | random_64 | 64 | 64/64 (100.00%) | 168/168 (100.00%) | 168/168 (100.00%) | 336/336 (100.00%) | 52/52 (100.00%) | 0/0 (N/A) | 0/0 | yes |
| carry_save_adder | 8 | equal_budget_random | 559 | 64/64 (100.00%) | 168/168 (100.00%) | 168/168 (100.00%) | 336/336 (100.00%) | 52/52 (100.00%) | 0/0 (N/A) | 0/0 | yes |
| carry_save_adder | 8 | closure | 559 | 64/64 (100.00%) | 168/168 (100.00%) | 168/168 (100.00%) | 336/336 (100.00%) | 52/52 (100.00%) | 0/0 (N/A) | 0/0 | yes |
| carry_save_adder | 16 | smoke | 3 | 18/128 (14.06%) | 18/336 (5.36%) | 5/336 (1.49%) | 23/672 (3.42%) | 15/92 (16.30%) | 0/0 (N/A) | 0/0 | yes |
| carry_save_adder | 16 | random_64 | 64 | 128/128 (100.00%) | 336/336 (100.00%) | 336/336 (100.00%) | 672/672 (100.00%) | 92/92 (100.00%) | 0/0 (N/A) | 0/0 | yes |
| carry_save_adder | 16 | equal_budget_random | 591 | 128/128 (100.00%) | 336/336 (100.00%) | 336/336 (100.00%) | 672/672 (100.00%) | 92/92 (100.00%) | 0/0 (N/A) | 0/0 | yes |
| carry_save_adder | 16 | closure | 591 | 128/128 (100.00%) | 336/336 (100.00%) | 336/336 (100.00%) | 672/672 (100.00%) | 92/92 (100.00%) | 0/0 (N/A) | 0/0 | yes |
| carry_save_adder | 32 | smoke | 3 | 34/256 (13.28%) | 18/672 (2.68%) | 5/672 (0.74%) | 23/1344 (1.71%) | 15/172 (8.72%) | 0/0 (N/A) | 0/0 | yes |
| carry_save_adder | 32 | random_64 | 64 | 256/256 (100.00%) | 672/672 (100.00%) | 672/672 (100.00%) | 1344/1344 (100.00%) | 172/172 (100.00%) | 0/0 (N/A) | 0/0 | yes |
| carry_save_adder | 32 | equal_budget_random | 655 | 256/256 (100.00%) | 672/672 (100.00%) | 672/672 (100.00%) | 1344/1344 (100.00%) | 172/172 (100.00%) | 0/0 (N/A) | 0/0 | yes |
| carry_save_adder | 32 | closure | 655 | 256/256 (100.00%) | 672/672 (100.00%) | 672/672 (100.00%) | 1344/1344 (100.00%) | 172/172 (100.00%) | 0/0 (N/A) | 0/0 | yes |
| csa_16bit | 16 | smoke | 3 | 34/128 (26.56%) | 293/483 (60.66%) | 16/483 (3.31%) | 309/966 (31.99%) | 44/89 (49.44%) | 0/0 (N/A) | 0/0 | yes |
| csa_16bit | 16 | random_64 | 64 | 128/128 (100.00%) | 483/483 (100.00%) | 483/483 (100.00%) | 966/966 (100.00%) | 89/89 (100.00%) | 0/0 (N/A) | 0/0 | yes |
| csa_16bit | 16 | equal_budget_random | 591 | 128/128 (100.00%) | 483/483 (100.00%) | 483/483 (100.00%) | 966/966 (100.00%) | 89/89 (100.00%) | 0/0 (N/A) | 0/0 | yes |
| csa_16bit | 16 | closure | 591 | 128/128 (100.00%) | 483/483 (100.00%) | 483/483 (100.00%) | 966/966 (100.00%) | 89/89 (100.00%) | 0/0 (N/A) | 0/0 | yes |
| Total | - | smoke | 30 | 247/2109 (11.71%) | 920/2742 (33.55%) | 595/2742 (21.70%) | 1515/5484 (27.63%) | 665/1488 (44.69%) | 39/69 (56.52%) | 0/0 | yes |
| Total | - | random_64 | 640 | 1435/2109 (68.04%) | 2695/2742 (98.29%) | 2695/2742 (98.29%) | 5390/5484 (98.29%) | 1441/1488 (96.84%) | 67/69 (97.10%) | 0/0 | yes |
| Total | - | equal_budget_random | 22879 | 2035/2109 (96.49%) | 2742/2742 (100.00%) | 2742/2742 (100.00%) | 5484/5484 (100.00%) | 1488/1488 (100.00%) | 69/69 (100.00%) | 0/0 | yes |
| Total | - | closure | 22879 | 2109/2109 (100.00%) | 2742/2742 (100.00%) | 2742/2742 (100.00%) | 5484/5484 (100.00%) | 1488/1488 (100.00%) | 69/69 (100.00%) | 0/0 | yes |

### Single-fault detection at 16 bits

Each cell gives Verilator/Icarus outcomes. K means a checker assertion fired. S means all vectors passed. A build failure or unexpected exit aborts the run. Each fault uses a fresh RTL copy and the same stimulus as its clean DUT.

| Architecture | Fault | smoke | random_64 | equal_budget_random | closure |
|---|---|---|---|---|---|
| alu | invert borrow | K/K | K/K | K/K | K/K |
| alu | wrong overflow sign | S/S | K/K | K/K | K/K |
| alu | zero-fill signed shift | S/S | S/S | K/K | K/K |
| booth_multiplier | swap recoding actions | K/K | K/K | K/K | K/K |
| booth_multiplier | truncate accumulator | S/S | S/S | S/S | K/K |
| booth_multiplier | early valid | K/K | K/K | K/K | K/K |
| booth_multiplier | out-of-range input bit | K/K | K/K | K/K | K/K |
| carry_save_adder | drop majority term | K/K | K/K | K/K | K/K |
| carry_save_adder | OR instead of XOR | K/K | K/K | K/K | K/K |
| csa_16bit | disable subtract inversion | K/K | K/K | K/K | K/K |
| csa_16bit | penultimate carry tap | S/S | K/K | K/K | K/K |
| csa_16bit | drop stage 8 carry | K/K | K/K | K/K | K/K |
| Total | Kills | 8/12 / 8/12 | 10/12 / 10/12 | 11/12 / 11/12 | 12/12 / 12/12 |
| Total | Agreement | 12/12 | 12/12 | 12/12 | 12/12 |

### Legacy RTL repairs relative to the feature commit's parent (HEAD~1)

Three functional defects were repaired.

- `alu.v` arithmetic and shift outputs were undriven and flags were fixed. Subtraction now reports borrow.
- `booth_multiplier.v` had competing drivers, an out-of-range bit index and insufficient signed width for MIN_INT. The multiplier and substep now use one sequential datapath and a widened intermediate.
- `csa_16bit.v` had an undersized carry bus and tapped the penultimate carry. It now returns the final carry.

One strict-lint defect in `csa.v` used an undeclared implicit scalar net `j`. The net is now explicit.

Scope covers open-source RTL functional simulation and bit-level toggle and line coverage. Physical FPGA board emulation, post-synthesis gate-level SDF timing and commercial SystemVerilog SVA/UVM licenses are outside scope. Coverage refers to the defined points and faults only.
<!-- hdlopt-coverage-benchmark:end -->
