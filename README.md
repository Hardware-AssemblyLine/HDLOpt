# HDLOpt

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![CI](https://github.com/uzairgheewala/hdlopt/workflows/CI/badge.svg)](https://github.com/uzairgheewala/hdlopt/actions)
[![Documentation Status](https://readthedocs.org/projects/hdlopt/badge/?version=latest)](https://hdlopt.readthedocs.io/en/latest/?badge=latest)
[![PyPI version](https://badge.fury.io/py/hdlopt.svg)](https://badge.fury.io/py/hdlopt)
[![Modules Implemented](https://img.shields.io/badge/Modules%20Implemented-0%25-red)]()

HDLOpt is a comprehensive toolset for optimizing and analyzing hardware description language (HDL) code, with a focus on Verilog (for now). It provides robust parsing, analysis, and optimization capabilities for HDL designs.

## Table of Contents

1. [Installation](#installation)
2. [Features](#features)
3. [Usage](#usage)
4. [Architecture](#architecture)

## Prerequisites

- Python 3.8+
- One of the following HDL simulators:
  - ModelSim
  - Icarus Verilog (iverilog)
- For netlist, resource usage analyses:
  - Yosys synthesis tool
  - OSS CAD Suite (recommended for Windows users)
  - Graphviz
- For timing, power analyses:
  - Vivado

### Installation

1. Clone the repository:

```bash
git clone https://github.com/yourusername/hdlopt.git
cd hdlopt
```

2. Create and activate a virtual environment:

```bash
# On Linux/MacOS
python -m venv venv
source venv/bin/activate

# On Windows
python -m venv venv
venv\Scripts\activate
```

3. Install required packages:

```bash
pip install -r requirements.txt
```

### Environment Setup

#### ModelSim/Questa Setup

1. Ensure ModelSim/Questa is installed and added to system PATH
2. Verify installation:

```bash
vlog -version
vsim -version
```

#### Icarus Verilog Setup

1. Install Icarus Verilog:

```bash
# Ubuntu/Debian
sudo apt-get install iverilog

# MacOS
brew install icarus-verilog

# Windows
# Download installer from http://bleyer.org/icarus/
```

2. Verify installation:

```bash
iverilog -v
```

#### Yosys Setup

1. Install Yosys:

```bash
# Ubuntu/Debian
sudo apt-get install yosys

# MacOS
brew install yosys

# Windows
# Install OSS CAD Suite from https://github.com/YosysHQ/oss-cad-suite-build
```

2. Verify installation:

```bash
yosys --version
```

## Features

- **Robust Verilog Parsing**: Multi-mode parsing engine with native and PyVerilog backends
- **Modular Pattern Matching**: Flexible pattern matching for HDL code analysis
- **JSON Serialization**: Standardized format for storing and exchanging HDL component data
- **Automated Testbench Generation**: Intelligent testbench creation with configurable parameters
- **Resource Usage Analysis**: Design analysis using Yosys with detailed metrics
- **Timing Analysis**: Critical path and timing constraint analysis using Vivado
- **Power Analysis**: Dynamic and static power analysis with supply usage details
- **Waveform Analysis**: VCD waveform parsing and visualization with timing checks
- **Schematic Generation**: Gate-level schematic visualization using Yosys+Graphviz and Vivado
- **Comprehensive Reporting**: PDF report generation for all analysis results
- **Recursive Analysis**: Support for hierarchical designs and submodule analysis
- **Experiment Management**: Automated tracking and comparison of HDL design iterations
- **Run Management**: Unified runner interface for all analyses with experiment tracking
- **Analysis Versioning**: Version control and history tracking for HDL components
- **Design Comparison**: Detailed comparison between different design iterations

## Usage

### Parsing Verilog Files

HDLOpt provides two parsing modes: native parsing and PyVerilog-based parsing. Here's how to use them:

```python
from hdlopt.scripts.parsing import VerilogParser, ParserMode

# Using native parser (default)
parser = VerilogParser(mode=ParserMode.NATIVE)
modules = parser.parse_file("path/to/your/design.v")

# Using PyVerilog parser (if PyVerilog is installed)
parser = VerilogParser(mode=ParserMode.PYVERILOG)
modules = parser.parse_file("path/to/your/design.v")
```

### Working with Parsed Modules

Once you've parsed a Verilog file, you can work with the module objects:

```python
for module in modules:
    # Access module properties
    print(f"Module name: {module.name}")
    print(f"Parameters: {module.parameters}")
    print(f"Inputs: {[input.name for input in module.inputs]}")
    print(f"Outputs: {[output.name for output in module.outputs]}")

    # Serialize to JSON
    module.serialize_to_json("output.json")
```

### JSON Output Format

The parser produces standardized JSON output for each module. Here's an example:

```json
{
    "component_name": "complex_alu",
    "parameters": [
        {
            "name": "WIDTH",
            "value": "8",
            "description": "Data width parameter"
        }
    ],
    "inputs": [
        {
            "name": "clk",
            "type": "wire",
            "sign": "unsigned",
            "bit_width": "1",
            "comment": "System clock",
            "default_value": "1'b0"
        }
    ],
    "outputs": [...],
    "internals": [...],
    "mode": "sequential",
    "submodules": ["full_adder", "carry_lookahead"]
}
```

## Architecture

### Parser Architecture

The parsing system is built with a flexible, extensible architecture:

- **Base Parser Interface**: Defined in `VerilogParserBase`
- **Implementation Modes**:
  - Native Parser: Pure Python implementation using regex and state machines
  - PyVerilog Parser: Wrapper around PyVerilog's parsing capabilities
- **Core Components**:
  - Signal Class: Represents Verilog signals (inputs, outputs, wires, regs)
  - VerilogModule Class: Represents complete Verilog module structure
  - Pattern Matching System: Flexible pattern matching for code analysis

### Pattern Matching System

The pattern matching system supports multiple strategies:

- **String Matching**: Exact string comparison
- **Substring Matching**: Partial string matching with optional count constraints
- **Regex Matching**: Regular expression-based pattern matching

### Testbench Generation

The testbench generator creates comprehensive testbenches for Verilog modules:

```python
from hdlopt.scripts.testbench.core import TestbenchGenerator
from hdlopt.rules.base import Rule

# Create generator with rules
generator = TestbenchGenerator(
    component_name="adder",
    rules=[AdderRule()],
    constraints=ConstraintConfig(
        param_constraints={"adder": lambda n: n <= 64},
        input_constraints={"adder": {"a": lambda r: r[0] >= 0}}
    ),
    timing=TimingConfig(
        clk_period=10,
        operation_delay=20
    )
)

# Generate testbenches
generator.generate(recursive=True)  # Also generates for submodules
```

### Advanced Analysis

#### Resource Analysis

Analyze HDL designs using the ResourceAnalyzer:

#### Timing Analysis

Analyze timing constraints and critical paths using Vivado:

```python
from hdlopt.scripts.analysis.timing import TimingAnalyzer, TimingConfig

# Configure timing analysis
config = TimingConfig(
    clk_period={"clk": 10, "clk_div2": 20},  # Clock periods in ns
    operation_delay=5,
    rule_delay={"adder": "wait(valid);"}
)

# Create analyzer and run analysis
analyzer = TimingAnalyzer("adder", config)
results = analyzer.analyze()
```

#### Power Analysis

Analyze power consumption:

```python
from hdlopt.scripts.analysis.power import PowerAnalyzer, PowerConfig

# Configure power analysis
config = PowerConfig(
    temperature=85.0,  # Junction temperature
    process="typical",
    toggle_rate=0.5
)

# Create analyzer and run analysis
analyzer = PowerAnalyzer("adder", config)
results = analyzer.analyze()
```

#### Waveform Analysis

Analyze VCD waveforms:

```python
from hdlopt.scripts.analysis.waveform import WaveformAnalyzer, WaveformConfig

# Configure waveform analysis
config = WaveformConfig(
    signals=["clk", "rst", "data_in", "data_out"],
    include_value_changes=True,
    include_timing_violations=True
)

# Create analyzer and analyze VCD file
analyzer = WaveformAnalyzer("adder", config)
results = analyzer.analyze("simulation.vcd")
```

#### Schematic Generation

Generate gate-level schematics using either Yosys+Graphviz or Vivado:

````python
from hdlopt.scripts.analysis.schematic import (
    SchematicGenerator, SchematicConfig, SchematicTool, SchematicFormat
)

# Using Yosys + Graphviz
config = SchematicConfig(
    tool=SchematicTool.YOSYS,
    format=SchematicFormat.PNG,
    graph_attrs={'rankdir': 'LR'}
)

# Generate schematic
generator = SchematicGenerator("adder", config)
schematic_path = generator.generate()

# Using Vivado
vivado_config = SchematicConfig(
    tool=SchematicTool.VIVADO,
    format=SchematicFormat.PDF
)
vivado_gen = SchematicGenerator("adder", vivado_config)
vivado_path = vivado_gen.generate()

```python
from hdlopt.scripts.analysis.resource import ResourceAnalyzer, ResourceAnalysisConfig

# Configure analysis
config = ResourceAnalysisConfig(
    increment_rules={
        "adder": {
            "param_name": "WIDTH",
            "cell_type": "full_adder",
            "increment_per_param": 1,
            "base_value": 4
        }
    },
    recursive=True
)

# Create analyzer and run analysis
analyzer = ResourceAnalyzer("adder", config)
results = analyzer.analyze()
````

### Testbench Runner

Execute generated testbenches:

```python
from hdlopt.scripts.testbench.runner import TestbenchRunner

# Create runner
runner = TestbenchRunner(
    simulator="modelsim",  # or "iverilog"
    timeout=300
)

# Run testbenches recursively
results = runner.run_recursive(
    component_name="adder",
    base_dir="generated",
    force_recompile=False
)

# Check results
for result in results:
    print(f"Component: {result.component_name}")
    print(f"Tests passed: {result.passed_tests}/{result.num_tests}")
```

### Analysis Outputs

#### Resource Analysis Output

The resource analyzer produces detailed metrics in JSON format:

#### Timing Analysis Output

The timing analyzer produces timing path and constraint analysis data:

```json
{
    "timing_summary": {
        "wns": -2.5,        // Worst Negative Slack
        "tns": -10.3,       // Total Negative Slack
        "whs": 0.5,         // Worst Hold Slack
        "failing_endpoints": 3,
        "total_endpoints": 100
    },
    "clock_summary": [{
        "name": "clk",
        "period": 10.0,
        "wns": -2.5,
        "tns": -5.2,
        "failing_endpoints": 2
    }],
    "path_groups": [...],
    "inter_clock": [...]
}
```

#### Power Analysis Output

The power analyzer provides detailed power consumption data:

```json
{
  "summary": {
    "total_on_chip": 1.5, // Watts
    "dynamic": 0.8,
    "static": 0.7,
    "effective_thetaja": 28.4,
    "junction_temp": 85.0
  },
  "on_chip_components": [
    {
      "name": "Clocking",
      "power": 0.2,
      "used": 1,
      "utilization": 25.0
    }
  ],
  "power_supply": [
    {
      "source": "Vccint",
      "voltage": 1.0,
      "total_current": 0.5,
      "dynamic_current": 0.3,
      "static_current": 0.2
    }
  ]
}
```

#### Waveform Analysis Output

The waveform analyzer provides timing and signal analysis data:

````json
{
    "signals": {
        "clk": {
            "transitions": 1000,
            "toggle_rate": 0.5,
            "min_pulse_width": 4.2
        }
    },
    "timing_violations": [{
        "type": "setup",
        "time": 156.2,
        "slack": -0.5,
        "source": "reg1",
        "destination": "reg2"
    }],
    "glitches": [{
        "signal": "data",
        "time": 245.8,
        "width": 0.6
    }]
}

```json
{
    "4": {  // WIDTH=4 configuration
        "test_module": {
            "wire_count": 10,
            "wire_bits": 32,
            "port_count": 5,
            "port_bits": 16,
            "cell_count": 3,
            "hierarchy_depth": 2,
            "cells": {
                "full_adder": 2,
                "half_adder": 1
            },
            "raw_gates": {
                "$_AND_": 4,
                "$_XOR_": 2
            },
            "sub_modules": {
                "half_adder": 1
            }
        }
    }
}
````

### PDF Reports

HDLOpt generates comprehensive PDF reports for all analysis types:

- **Testbench Reports**: Include test configurations, pass/fail statistics, and detailed test case results
- **Resource Reports**: Show resource utilization with:
  - Gate-level metrics
  - Hierarchy analysis
  - Cell usage statistics
  - Raw gate counts
- **Timing Reports**: Include:
  - Setup/hold timing analysis
  - Clock domain summaries
  - Critical path details
  - Inter-clock transfers
- **Power Reports**: Show:
  - On-chip power breakdown
  - Supply voltage/current analysis
  - Thermal metrics
  - Component-level power usage
- **Waveform Reports**: Display:
  - Signal transition analysis
  - Timing violation details
  - Glitch detection
  - Clock domain analysis
- **Schematic Reports**: Present:
  - Gate-level diagrams
  - Hierarchical views
  - Module interconnections
  - Signal flow visualization

## Run Management

HDLOpt provides a unified runner interface for executing all analyses and managing experiments:

### Basic Usage

```python
from hdlopt.runner import HDLAnalysisRunner, RunnerConfig, AnalysisType

# Configure runner
config = RunnerConfig(
    analyses=[AnalysisType.TESTBENCH, AnalysisType.TIMING],
    output_dir="generated",
    simulator="modelsim",
    recursive=True,
    experiment_name="adder_optimization",
    experiment_version="2.0",
    experiment_desc="Optimizing adder critical path",
    experiment_tags={"optimization": "timing", "target": "fpga"}
)

# Create and run
runner = HDLAnalysisRunner(config)
run_id = runner.run(["adder"])  # Returns experiment run ID
```

### Command Line Interface

```bash
# Run all analyses on a module
python -m hdlopt.runner analyze adder -a all

# Run specific analyses
python -m hdlopt.runner analyze counter -a testbench timing -n "Counter_Opt1"

# List all experiment runs
python -m hdlopt.runner list-runs

# Show specific run details
python -m hdlopt.runner show-run run_20240124_123456

# Compare two runs
python -m hdlopt.runner compare run_1 run_2

# Show component history
python -m hdlopt.runner history counter
```

## Experiment Management

HDLOpt automatically tracks and manages design iterations and analysis results:

### Experiment Tracking

```python
from hdlopt.scripts.experiment_manager import ExperimentManager, ExperimentConfig

# Configure experiment
config = ExperimentConfig(
    name="adder_optimization",
    version="2.0",
    description="Optimizing adder critical path",
    tags={"target": "fpga"}
)

# Create manager
manager = ExperimentManager(config)

# Track new run
run_id = manager.start_run(
    components=["adder.v"],
    config={"param_WIDTH": 32}
)

# Update metrics
manager.update_metrics(run_id, {
    "timing_wns": -2.5,
    "power_total": 1.2
})

# Add artifacts
manager.add_artifact(run_id, "timing_report", "adder_timing.pdf")
```

### Version History

```python
# Get component history
history = manager.get_component_history("adder")
for entry in history:
    print(f"Version: {entry['version']}")
    print(f"Timestamp: {entry['timestamp']}")
    print(f"Metrics: {entry['metrics']}")

# Compare versions
comparison = manager.compare_runs("run_1", "run_2")
print(f"Changes: {comparison['component_changes']}")
print(f"Metric Differences: {comparison['metric_changes']}")
```

## Test Optimization

### Basic Usage

```python
from hdlopt.scripts.testbench.manager import IntegratedTestManager
from hdlopt.scripts.testbench.optimizer import TestOptimizer, ModuleComplexity

# Create manager with optimization
manager = IntegratedTestManager(
    component_name="adder",
    rules=rules,
    max_parallel=4,
    target_cases_per_file=1000,
    simulator="modelsim"
)

# Load module details
with open("adder_details.json") as f:
    module_details = json.load(f)

# Plan tests with optimization
test_plan = manager.plan_tests(
    module_details=module_details,
    desired_cases=1000,
    available_time=300  # 5 minute timeout
)

# Execute optimized test plan
results = manager.execute_test_plan(
    plan=test_plan,
    module_details=module_details,
    recursive=True
)
```

### Edge Case Detection

```python
from hdlopt.scripts.testbench.optimizer import TestOptimizer

optimizer = TestOptimizer(base_path="generated")

# Get input ranges for module
input_ranges = {
    "a": [0, 255],
    "b": [0, 255],
    "cin": [0, 1]
}

# Identify edge cases
edge_cases = optimizer.identify_edge_cases(
    input_ranges,
    special_signals={"clk", "rst"}
)

# Generate distribution-based test cases
regular_cases = optimizer.generate_test_distribution(
    input_ranges,
    num_cases=1000,
    granularity=0.1
)
```

### Coverage Analysis

```python
# Generate coverage matrix
coverage_matrix = optimizer.generate_coverage_matrix(
    test_cases=test_cases,
    input_ranges=input_ranges
)

# Generate coverage report
coverage_report = optimizer.generate_coverage_report(
    test_cases=test_cases,
    input_ranges=input_ranges
)

# Visualize coverage
optimizer.visualize_coverage(
    test_cases=test_cases,
    input_ranges=input_ranges,
    output_path="coverage_plot.png"
)
```

### Adaptive Test Planning

```python
# Calculate module complexity
complexity = optimizer.calculate_module_complexity(module_details)
complexity_score = complexity.calculate_score()

# Estimate execution time
est_time = optimizer.estimate_execution_time(
    complexity=complexity,
    num_cases=len(test_cases)
)

# Optimize test selection if needed
if est_time > available_time:
    optimized_cases = optimizer.optimize_test_selection(
        test_cases=test_cases,
        input_ranges=input_ranges,
        target_cases=int(len(test_cases) * 0.7)
    )
```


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
