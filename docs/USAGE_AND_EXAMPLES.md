# Usage and Examples

## CLI Reference

- `ste-writer audit <file> [--max-words 25] [--json]`
- `ste-writer <file> [--max-words 25] [--json]`

## Disabling the Rust Worker

Set `STE_WRITER_DISABLE_RUST=1` to force the 1:1 pure-Python fallback.

## Runnable Scripts

- `examples/01_quickstart.py`: Compares clean technical prose against passive/fluff/semicolon violations.
- `examples/02_real_world_pipeline.py`: Demonstrates a documentation CI gate.
- `examples/03_edge_cases_and_benchmark.py`: Benchmarks 1,000-sentence throughput on Python vs Rust.
