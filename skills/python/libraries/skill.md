---
skill_name: python_preferred_libraries
version: 1.2.0
tags: [architecture, libraries, third-party, devops]
---
# Python Preferred Libraries

## Paths and Files

* **pathlib**: Use `pathlib.Path` exclusively.
* **Signal:** `(base / "sub" / "file.txt").write_text(data)` is the standard. Avoid `os.path`.
* **File watching**: `watchfiles` for monitoring file system changes (Rust-based, very fast).

---

## Command Line & Orchestration

* **Small/Standard:** Use `argparse` (Standard Lib) to minimize dependencies.
* **Large/Complex:** Use `typer`. It leverages type hints for CLI definitions, making it the most token-efficient way to build complex interfaces.
* **Rich Output:** `rich` for beautiful terminal formatting, progress bars, tables, and syntax highlighting. Only when end user is human.
* **Process management:** `subprocess` (Standard Lib) for simple cases, `asyncio.create_subprocess_exec` for async.

---

## Data Engineering & Manipulation

* **Dataframes:** Prefer **polars** or **ibis**. Avoid `pandas` unless specifically requested.
* **Serialization:** Use `msgspec` or `orjson` for ultra-fast, type-safe JSON/MessagePack handling.
* **CSV/Tabular:** `polars.read_csv()` or `csv` module (Standard Lib) for simple cases.
* **Data validation:** `pydantic` for structured validation, `pandera` for dataframe validation.
* **Arrow/Parquet:** `pyarrow` for columnar data interchange.

---

## Database & Persistence

* **File-based:** `sqlite3` (Standard Lib) for general use.
* **OLAP/Analytics:** `duckdb` for high-performance analytical queries on local files (Parquet/CSV).
* **ORM/Models:** Use `peewee` for simple CRUD. Use `SQLAlchemy` + `alembic` only for enterprise-grade migrations.
* **Key-Value Store:** `shelve` (Standard Lib) for simple persistence.

---

## Networking & APIs

* **Server:** `fastapi` is the gold standard.
* **Client:** `httpx` for both sync and async requests.
* **Validation:** `pydantic` for all data modeling and settings management.
* **WebSockets:** `websockets` for async WS, built-in FastAPI support for server-side.
* **GraphQL:** `strawberry` for modern Python-first GraphQL APIs.
* **gRPC:** `grpcio` for high-performance RPC.

---

## Async & Concurrency

* **Event Loop:** `asyncio` (Standard Lib) is the foundation.
* **Structured Concurrency:** `trio` for safer async patterns, or `anyio` for compatibility layer.
* **Task Queue:** `celery` for distributed tasks, `rq` for simpler Redis-based queues.
* **Parallel Processing:** `concurrent.futures` (Standard Lib) for thread/process pools, `multiprocessing` for CPU-bound work.

---


## Configuration & Environment

* **Settings:** **pydantic-settings** for type-safe configuration from env vars.
* **Env Files:** `python-dotenv` for loading `.env` files.
* **Config Files:** Prefer TOML format with `tomli` (backport) or `tomllib` (Python 3.11+). Use `pyyaml` for YAML if needed.

---

## Date & Time

* **Modern:** `zoneinfo` (Standard Lib, Python 3.9+) for timezone handling.
* **Parsing/Manipulation:** `pendulum` or `arrow` for human-friendly datetime ops.
* **Avoid:** `pytz` (superseded by `zoneinfo`), avoid `dateutil` for new code.

---

## Text Processing

* **Regex:** `re` (Standard Lib) for standard patterns.
* **Fuzzy Matching:** `rapidfuzz` (fast Rust-based fuzzy string matching).
* **Templates:** `jinja2` for HTML/text templating.
* **Markdown:** `markdown` or `mistune` for parsing/rendering.


---

## Scientific & Numerical

* **Arrays:** `numpy` remains the foundation for numerical computing.
* **Scientific:** `scipy` for algorithms, optimization, signal processing.
* **Stats:** `statsmodels` for statistical modeling, `scikit-learn` for ML.

---

## Web Scraping & Automation

* **HTTP Client:** **httpx** (see Networking).
* **HTML Parsing:** `beautifulsoup4` with `lxml` parser, or `selectolax` for performance.
* **Browser Automation:** `playwright` (modern, async-first) over Selenium.
* **RSS/Feeds:** `feedparser` for parsing RSS/Atom feeds.

---

## Development Tools

* **Code Formatting:** `ruff format` (replaces Black, much faster).
* **Linting:** `ruff` (replaces flake8, pylint - 10-100x faster).
* **Type Checking:** `mypy` or `pyright` for static type analysis.
* **Import Sorting:** `ruff` with `isort` rules (built-in).
* **Pre-commit:** `pre-commit` for git hooks.

---

## Performance & Optimization

* **Profiling:** `cProfile` (Standard Lib) + `snakeviz` for visualization.
* **Memory:** `memray` for memory profiling.
* **Line Profiler:** `line_profiler` for line-by-line timing.

---

## Principles

1. **Prefer Standard Library** when it's sufficient (less dependencies).
2. **Choose Rust/Zig/C-based** alternatives when available for performance (`ruff`, `watchfiles`, `rapidfuzz`, `polars`).
3. **Type hints first**: Libraries that leverage typing (`typer`, `pydantic`, `msgspec`).
4. **Async-aware**: Modern libraries should support async/await patterns.
5. **Avoid legacy**: Skip `requests` (use `httpx`), `pytz` (use `zoneinfo`).

---
