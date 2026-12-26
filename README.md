# CI Pipeline Runner

A build pipeline should make dependencies and downstream failures explicit. This simulation provides controlled stage actions and a separate graph planner to expose why later work is blocked.

[![Tests](https://github.com/Ykpern/ci-pipeline-runner/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/ci-pipeline-runner/actions/workflows/tests.yml)

## Quick start

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/ci-pipeline-runner.git
cd ci-pipeline-runner
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## A failed quality stage blocks packaging

Compile and test precede a deliberately failing quality action. The pipeline reports failure; the dependency analysis counts one failed and one blocked stage rather than reporting the blocked package action as a failed execution.

`stages` contains names and predefined action labels; optional dependency lists are interpreted by the graph module.

Input from [`examples/scenario.json`](examples/scenario.json):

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

- Core pipeline status: `"failed"` (`status`)
- Graph stages that failed: `1` (`engineering_analysis.failed`)
- Dependent stages blocked: `1` (`engineering_analysis.blocked`)

## Prerequisites are a graph

The runner executes predefined demonstration stages while reporting success, failure or skipped stages. The dependency planner accepts explicit `depends_on` relationships or a default predecessor, validates names, detects a dependency cycle and marks stages blocked when prerequisites fail.

Explicit dependencies override the simple default linear chain. Check graph references and cycles before execution; stages with failed prerequisites should not be run merely to obtain another failure.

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

### Source paths

- [`pipeline_executor.py`](pipeline_executor.py) — Execute known demo actions. Code: `run`.
- [`build_report.py`](build_report.py) — Failure propagation report (scenario orchestration). Code: `base_run`, `run`.
- [`stage_dependency_graph.py`](stage_dependency_graph.py) — Resolve stage dependency graph. Code: `schedule`, `analyze`.

## Try another case

Add a stage that fails and another that depends on it; inspect how dependency state changes.

## Check the implementation

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_pipeline_executor.py
python test_build_report.py
python test_server.py
python test_stage_dependency_graph.py
python test_client.py
python test_batch_runner.py
```

[`test_stage_dependency_graph.py`](test_stage_dependency_graph.py) checks the sample invariants, including:

```python
self.assertEqual(report['failed'], 1)
self.assertEqual(report['blocked'], 1)
```

## Known limitations

This is a local learning model rather than a production CI runner, plugin executor or deployment tool.

<details>
<summary>HTTP and batch tools — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
