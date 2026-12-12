# BellTrace — Lab 4: Semantic Kernel Service Wrapper

**Student:** Divyabhanu Rana  
**Registration number:** 24215209  
**Class:** 6 BDA | **Course:** BDA403-6N – Agentic AI

## Problem and objectives
A fictional historic bell restoration workshop records target and measured acoustic frequencies. Manually cleaning and comparing these measurements is repetitive. BellTrace automates validation, percentage-deviation analysis and reporting through three registered native functions. The objective is to demonstrate modular data processing and Semantic Kernel function chaining without a paid AI service.

## Dataset
`data/inspection.csv` contains six synthetic records. `bell_id` identifies a bell; `target_hz` and `measured_hz` are frequencies in Hz. One measurement is missing and one is negative. `alternate.csv` includes a duplicate ID and a non-numeric measurement; `invalid.csv` contains no usable records. None of these are real conservation measurements. The first valid record of a bell ID is retained, and rejected records are logged with reasons. No missing frequencies are imputed. The threshold is a user-defined teaching parameter, not a conservation standard.

## Architecture
```mermaid
flowchart TD
    A[CSV text] --> B[Service wrapper: Kernel instance]
    B --> C[Invoke clean_records]
    C -->|Cleaned JSON| D[Invoke analyse_deviation]
    D -->|Analysed JSON| E[Invoke generate_report]
    E --> F[Report JSON]
    C --> G[Intermediate output]
    D --> G
```
The three decorated methods are registered together under the BellInspection plugin. `BellTraceService.invoke()` calls the named function through `await kernel.invoke()` with `KernelArguments`, checks the returned JSON and surfaces failures. `run_chain()` passes the actual returned JSON from one stage to the next. There is no LLM, dynamic planner or external API. The wrapper uses a fixed, deterministic order; it is not an autonomous agent.

## Native functions
| Function | Input | Output |
|---|---|---|
| clean_records | CSV text | Valid records and excluded-record log |
| analyse_deviation | Cleaned JSON, threshold | Signed deviation and boolean flag per record |
| generate_report | Analysed JSON | Counts, flagged IDs and descriptive statistics |

Deviation = (measured − target) / target × 100. A bell is flagged only when its absolute deviation exceeds the threshold. For B002, (490 − 500) / 500 × 100 = −2%. Pandas calculates descriptive summaries; the signed mean preserves direction while the absolute mean avoids cancellation. Percentages use valid records as the denominator. Per-record deviations are rounded to six decimals for reporting; classification uses the unrounded value.

## Install and run (Windows PowerShell)
Open this folder in VS Code. Use a separate environment so that Lab 3 dependencies are unaffected.
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
python -m unittest discover -s tests -v
python main.py --mode compare
```
The requirements pin Semantic Kernel 1.41.0. Python 3.11 or 3.12 can be used if a dependency has trouble installing on a newer interpreter. No API key is needed.

## Experiments
```powershell
python main.py --mode individual
python main.py --mode chain
python main.py --mode manual
python main.py --mode compare
python main.py --input data/alternate.csv --threshold 3 --output outputs/alternate
python main.py --input data/invalid.csv
python main.py --threshold -1
python main.py --input data/not_found.csv
```
`individual` explicitly invokes the three functions separately; `chain` uses the service wrapper; `manual` bypasses Semantic Kernel and calls the same core functions directly; `compare` checks equality of all three stages. Each successful run prints intermediate and final results and saves JSON files in `outputs/`. Invalid runs exit with status 1. Use distinct output paths for different datasets to avoid overwriting evidence.

## Reference results
The native/manual run was executed in the development environment; actual JSON is in `outputs/reference_manual/`.
| Metric | Result |
|---|---:|
| Total records | 6 |
| Valid records | 4 |
| Excluded records | 2 |
| Flagged records | 2 (B002, B005) |
| Flagged share of valid records | 50% |
| Mean signed deviation | 0.25% |
| Mean absolute deviation | 1.25% |
| Maximum absolute deviation | 2% |

## Testing and learning outcomes

All 18 automated tests were successfully executed on Windows, with a total execution time of 0.240 seconds.

| Test category | Passed | Failed |
|---|---:|---:|
| Native Python functions | 12 | 0 |
| Semantic Kernel integration | 6 | 0 |
| **Total** | **18** | **0** |

### Experimental validation

- Individual registered functions executed successfully.
- The complete three-stage function chain generated intermediate and final JSON outputs.
- Manual and Semantic Kernel execution produced identical results at all three stages.
- An alternative dataset was successfully processed using a different deviation threshold.
- Invalid datasets, negative thresholds and missing input files were handled appropriately.

### Experimental outputs

| Directory | Description |
|---|---|
| `outputs/chain/` | Complete Semantic Kernel function chain |
| `outputs/individual/` | Individual function execution |
| `outputs/manual/` | Native Python execution |
| `outputs/compare/` | Manual and automated execution comparison |
| `outputs/alternate/` | Alternative dataset analysis |
| `outputs/reference_manual/` | Original reference results |

### Learning outcomes

- Understanding Semantic Kernel plugin registration and invocation.
- Developing reusable native Python functions.
- Implementing sequential function chains.
- Transferring structured JSON data between processing stages.
- Implementing input validation and exception handling.
- Verifying consistency between manual and automated workflows.
- Understanding deterministic workflow orchestration without relying on an LLM.

Detailed experimental observations are available in [test_results.md](test_results.md), and execution screenshots are maintained in the `screenshots/` directory.