# CI Pipeline Runner

[![Tests](https://github.com/Ykpern/ci-pipeline-runner/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/ci-pipeline-runner/actions/workflows/tests.yml)

A build pipeline should make dependencies and downstream failures explicit. This simulation provides controlled stage actions and a separate graph planner to expose why later work is blocked.

## How it works

The runner executes predefined demonstration stages while reporting success, failure or skipped stages. The dependency planner accepts explicit `depends_on` relationships or a default predecessor, validates names, detects a dependency cycle and marks stages blocked when prerequisites fail.

### Dependency scheduling and failure propagation

The graph planner validates dependency names, repeatedly selects ready stages and blocks downstream stages whose prerequisites did not succeed.

```mermaid
flowchart TD
    A["Stage definitions"] --> B{"Unique names and known dependencies?"}
    B -->|No| X["Reject invalid graph"]
    B -->|Yes| C["Initialize pending stages and status map"]
    C --> D{"Pending stages remain?"}
    D -->|No| M["Report execution order and failures"]
    D -->|Yes| E["Find stages with completed dependency records"]
    E --> F{"Ready stages exist?"}
    F -->|No| Y["Reject dependency cycle"]
    F -->|Yes| G{"All dependencies successful?"}
    G -->|No| H["Mark stage blocked"]
    G -->|Yes| I{"Demo action is failure?"}
    I -->|Yes| J["Mark stage failed"]
    I -->|No| K["Mark stage successful"]
    H --> L["Record outcome and remove stage from pending"]
    J --> L
    K --> L
    L --> D
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/ci-pipeline-runner.git
cd ci-pipeline-runner
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`stages` contains names and predefined action labels; optional dependency lists are interpreted by the graph module.

| Field | Shape in the fixture |
| --- | --- |
| `stages` | array (4 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "stages": [
    {
      "name": "compile",
      "action": "compile"
    },
    {
      "name": "test",
      "action": "test"
    },
    {
      "name": "quality",
      "action": "failure"
    },
    {
      "name": "package",
      "action": "package"
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `status` | Core pipeline status | `"failed"` |
| `engineering_analysis.failed` | Graph stages that failed | `1` |
| `engineering_analysis.blocked` | Dependent stages blocked | `1` |

The `engineering_analysis` section comes from `stage_dependency_graph.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Add a stage that fails and another that depends on it; inspect how dependency state changes.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`pipeline_executor.py`](pipeline_executor.py) | Execute known demo actions. |
| [`build_report.py`](build_report.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`stage_dependency_graph.py`](stage_dependency_graph.py) | Resolve stage dependency graph. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `stage_dependency_graph.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_stage_dependency_graph.py`](test_stage_dependency_graph.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['failed'], 1)
self.assertEqual(report['blocked'], 1)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_pipeline_executor.py
python test_build_report.py
python test_server.py
python test_stage_dependency_graph.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

This is a local learning model rather than a production CI runner, plugin executor or deployment tool.
