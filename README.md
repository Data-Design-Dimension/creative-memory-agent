# creative-memory-agent

Companion memory agent for creative workflows, built on [Memanto](https://docs.memanto.ai/). See `AGENTS.md` for the project spec.

## Run

```sh
uv tool install memanto && memanto login   # once per machine; key stays in ~/.memanto/.env
memanto serve                              # local REST API on :8000
uv sync && uv run pytest -s                # integration tests (skipped if the server is down)
```

## Findings

- **Motion conflict test** (`tests/test_motion_conflict.py`): this test stores a Material Design 3 rule (cubic-bezier easing with a fixed duration) and an Apple WWDC23 rule (springs). Memanto flags them as a `contradiction`.
- **Memory types:** conflict detection scans only `fact` and `preference` memories, so creative rules must be stored as `preference`.
- **Timing:** detection lags recall by about 15–30s, and it still misses some runs.
