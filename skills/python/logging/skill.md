---
skill_name: python_logging_guide
version: 1.0.0
tags: [logging, observability, debugging, monitoring]
---
# Python Logging Guide

## Core Principles

1. **Use logging module**: Setup once, pass logger around (never use `print()`)
2. **Make logging configurable**: Support humans, agents, and monitoring systems
3. **Human logging**: Focus on readability (use `rich` for beautiful output)
4. **Agent logging**: Minimize tokens (use TOON formatter)
5. **System logging**: Structured JSON for machines (use `structlog`)

---

## Quick Start

```python
import logging
from pathlib import Path

# Create logger (do this once per module)
logger = logging.getLogger(__name__)

# Basic usage
logger.debug("Detailed diagnostic info")
logger.info("General informational messages")
logger.warning("Warning messages")
logger.error("Error messages")
logger.critical("Critical failures")

# With context
logger.info("Processing file", extra={"filename": "data.csv", "size": 1024})

# Exception logging
try:
    risky_operation()
except Exception as e:
    logger.exception("Operation failed")  # Includes traceback
```

---

## Logging for AI Agents (TOON Format)

**Purpose**: Ultra-compact, token-efficient logging for AI coding assistants.

### TOON Formatter Implementation

```python
import logging
import re

class ToonFormatter(logging.Formatter):
    """
    Token-Optimized Output Notation (TOON) formatter.

    Produces CSV-like compact log entries:
    logmsg[]{lvl,locus,msg}:
    I,module:42:func_name,Prcssng_fl
    E,api:89:fetch_data,Cnnct_fld
    X,db:123:query,TimeoutError:Cnnct_tmdt

    Features:
    - One header line, then one line per log entry
    - Vowel compression for messages
    - Compact exception formatting
    - ~80% token reduction vs standard logging
    """

    def __init__(self, max_msg_length=15, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._header_printed = False
        self.max_msg_length = max_msg_length
        # NOTE: _header_printed is not thread-safe. In multithreaded environments,
        # multiple threads may print the header simultaneously. Consider using
        # threading.Lock() if thread-safety is required.

    def compress(self, text):
        """Compress text by removing vowels, punctuation, and truncating."""
        # Remove punctuation that could interfere with CSV-like format
        s = re.sub(r'[.,;:!?"\']', '', text.strip())
        # Remove 'ing' suffix at word boundaries
        s = re.sub(r'ing\b', '', s)
        # Keep first char, remove vowels from rest
        if len(s) > 1:
            s = s[0] + re.sub(r'[aeiouAEIOU]', '', s[1:])
        # Replace spaces with underscores and truncate
        s = s.replace(' ', '_')
        return s[:self.max_msg_length].rstrip('_')

    def formatException(self, exc_info):
        """
        Format exception information in a compact, token-efficient way.

        Args:
            exc_info: Tuple of (exc_type, exc_value, traceback)

        Returns:
            Compact exception string: "X,file:line:func,ExceptionType:message"
        """
        exc_type, exc_value, exc_tb = exc_info

        # Navigate to the actual error location (last frame in traceback)
        tb = exc_tb
        while tb.tb_next:
            tb = tb.tb_next

        frame = tb.tb_frame
        filename = frame.f_code.co_filename.split('/')[-1].split('.')[0]  # Just filename, not full path
        lineno = tb.tb_lineno
        funcname = frame.f_code.co_name

        # Truncate exception message to avoid token bloat
        exc_msg = self.compress(str(exc_value))

        # Compact format: X,file:line:func,ExceptionType:message
        return f"X,{filename}:{lineno}:{funcname},{exc_type.__name__}:{exc_msg}"

    def format(self, record):
        header_prefix = ""
        if not self._header_printed:
            header_prefix = "logmsg[]{lvl,locus,msg}:\n"
            self._header_printed = True

        level_letter = record.levelname[0]
        locus = f"{record.module}:{record.lineno}:{record.funcName}"

        # Use custom toon message if provided, otherwise compress
        msg_val = getattr(record, 'toon', None) or self.compress(record.getMessage())

        toon_line = f"{level_letter},{locus},{msg_val}"

        # Add exception line if present (on a new line)
        if record.exc_info:
            toon_line += f"\n{self.formatException(record.exc_info)}"

        return header_prefix + toon_line
```

### TOON Setup

```python
import logging
from pathlib import Path

def setup_toon_logging(log_file=None, level=logging.INFO):
    """
    Configure TOON logging for AI agents.

    Args:
        log_file: Optional file path for log output
        level: Logging level (default: INFO)
    """
    logger = logging.getLogger()
    logger.setLevel(level)

    # Remove existing handlers
    logger.handlers.clear()

    # Console handler with TOON formatter
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(ToonFormatter(max_msg_length=15))
    logger.addHandler(console_handler)

    # Optional file handler
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(ToonFormatter(max_msg_length=15))
        logger.addHandler(file_handler)

    return logger

# Usage
logger = setup_toon_logging()
logger.info("Processing started")
logger.error("Connection failed")
```

### TOON with Custom Messages

```python
# Skip compression for specific messages
logger.info("Custom message", extra={"toon": "DB_CONN_OK"})

# Output:
# I,module:45:connect,DB_CONN_OK
```

### Example TOON Output

```
logmsg[]{lvl,locus,msg}:
I,main:12:startup,App_strtd
I,db:34:connect,Cnnctd_pstgrs
D,api:56:fetch,Ftchng_usr_dt
W,cache:78:get,Cch_mss
E,email:90:send,Fld_snd_ml
X,db:123:query,TimeoutError:Cnnct_tmdt_5s
```

---

## Logging for Humans (Rich)

**Purpose**: Beautiful, readable logs for developers and operators.

### Rich Setup

```python
import logging
from rich.logging import RichHandler
from rich.console import Console
from rich.theme import Theme

# Custom theme
custom_theme = Theme({
    "info": "cyan",
    "warning": "yellow",
    "error": "bold red",
    "critical": "bold white on red",
})

console = Console(theme=custom_theme)

def setup_rich_logging(level=logging.INFO, show_time=True, show_path=True):
    """
    Configure Rich logging for human-readable output.

    Args:
        level: Logging level
        show_time: Show timestamps
        show_path: Show file path in logs
    """
    logging.basicConfig(
        level=level,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[
            RichHandler(
                console=console,
                rich_tracebacks=True,
                tracebacks_show_locals=True,
                show_time=show_time,
                show_path=show_path,
                markup=True,
            )
        ],
    )

    return logging.getLogger()

# Usage
logger = setup_rich_logging()
logger.info("Application started")
logger.warning("Low disk space")
logger.error("Failed to connect to database")
```

### Rich with Markup

```python
# Use Rich markup in log messages
logger.info("[bold green]✓[/] Database connection established")
logger.warning("[yellow]⚠[/] Cache miss for key: [cyan]user:123[/]")
logger.error("[bold red]✗[/] Failed to process [magenta]payment_123[/]")

# Pretty-print data structures
from rich.pretty import pprint
data = {"user": "alice", "items": [1, 2, 3]}
logger.info("Received data:")
pprint(data)
```

### Rich Progress Logs

```python
from rich.progress import Progress, SpinnerColumn, TextColumn

with Progress(
    SpinnerColumn(),
    TextColumn("[progress.description]{task.description}"),
    console=console,
) as progress:
    task = progress.add_task("Processing files...", total=100)

    for i in range(100):
        process_file(i)
        progress.update(task, advance=1)
        logger.debug(f"Processed file {i}")
```

---

## Logging for Systems (Structured JSON)

**Purpose**: Machine-readable logs for monitoring, alerting, and analysis.

### Structlog Setup

```python
import structlog
import logging

def setup_structured_logging(log_file=None, level=logging.INFO):
    """
    Configure structured JSON logging for production systems.

    Outputs:
    {"event": "request_processed", "level": "info", "timestamp": "2026-02-04T10:30:45Z",
     "user_id": "123", "duration_ms": 45, "status": 200}
    """

    # Configure standard logging
    logging.basicConfig(
        format="%(message)s",
        level=level,
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(log_file) if log_file else logging.NullHandler(),
        ],
    )

    # Configure structlog
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer(),
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    return structlog.get_logger()

# Usage
logger = setup_structured_logging(log_file="app.log")

logger.info("user_login", user_id="alice", ip="192.168.1.1", method="oauth")
logger.error("payment_failed", user_id="bob", amount=99.99, error="card_declined")
logger.warning("rate_limit_exceeded", user_id="charlie", endpoint="/api/data", count=1001)
```

### Structlog with Context

```python
import structlog

logger = structlog.get_logger()

# Bind context that persists across log calls
log = logger.bind(request_id="req-123", user_id="alice")

log.info("request_started", method="GET", path="/api/users")
log.info("database_query", table="users", duration_ms=12)
log.info("request_completed", status=200, duration_ms=45)

# Output (3 separate JSON lines):
# {"event": "request_started", "request_id": "req-123", "user_id": "alice", ...}
# {"event": "database_query", "request_id": "req-123", "user_id": "alice", ...}
# {"event": "request_completed", "request_id": "req-123", "user_id": "alice", ...}
```

### Structlog Best Practices

```python
# Use consistent event names (noun_verb pattern)
logger.info("user_created", user_id=123, email="alice@example.com")
logger.info("payment_processed", payment_id=456, amount=99.99)
logger.info("email_sent", recipient="bob@example.com", template="welcome")

# Add metrics as structured fields
logger.info("api_request",
    endpoint="/api/data",
    method="GET",
    status=200,
    duration_ms=45,
    cache_hit=True,
)

# Log errors with full context
try:
    process_payment(payment_id)
except PaymentError as e:
    logger.exception("payment_failed",
        payment_id=payment_id,
        user_id=user.id,
        error_code=e.code,
    )
```

---

## Multi-Format Logging (All Three)

**Purpose**: Support different log formats based on environment or use case.

### Environment-Based Configuration

```python
import os
import logging
import structlog
from rich.logging import RichHandler

def setup_logging(
    mode: str = None,
    level: int = logging.INFO,
    log_file: str = None,
):
    """
    Setup logging based on mode: 'toon', 'rich', 'structured', or auto-detect.

    Auto-detection:
    - TOON: if AI_AGENT env var is set
    - Structured: if PRODUCTION env var is set
    - Rich: otherwise (development)
    """

    if mode is None:
        if os.getenv("AI_AGENT"):
            mode = "toon"
        elif os.getenv("PRODUCTION"):
            mode = "structured"
        else:
            mode = "rich"

    logger = logging.getLogger()
    logger.setLevel(level)
    logger.handlers.clear()

    if mode == "toon":
        # TOON formatter for AI agents
        handler = logging.StreamHandler()
        handler.setFormatter(ToonFormatter(max_msg_length=15))
        logger.addHandler(handler)

        if log_file:
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(ToonFormatter())
            logger.addHandler(file_handler)

    elif mode == "rich":
        # Rich handler for humans
        logging.basicConfig(
            level=level,
            format="%(message)s",
            handlers=[RichHandler(rich_tracebacks=True, markup=True)],
        )

        if log_file:
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(
                logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            )
            logger.addHandler(file_handler)

    elif mode == "structured":
        # Structured JSON for systems
        logging.basicConfig(
            format="%(message)s",
            level=level,
            handlers=[logging.StreamHandler()],
        )

        structlog.configure(
            processors=[
                structlog.stdlib.filter_by_level,
                structlog.stdlib.add_log_level,
                structlog.processors.TimeStamper(fmt="iso"),
                structlog.processors.StackInfoRenderer(),
                structlog.processors.format_exc_info,
                structlog.processors.JSONRenderer(),
            ],
            logger_factory=structlog.stdlib.LoggerFactory(),
            cache_logger_on_first_use=True,
        )

        if log_file:
            file_handler = logging.FileHandler(log_file)
            logger.addHandler(file_handler)

    return logger

# Usage
logger = setup_logging()  # Auto-detects based on environment
logger.info("Application started")
```

### CLI Configuration

```python
import argparse
import logging

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--log-format",
        choices=["toon", "rich", "structured"],
        help="Logging format",
    )
    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
    )
    parser.add_argument("--log-file", help="Log file path")

    args = parser.parse_args()

    logger = setup_logging(
        mode=args.log_format,
        level=getattr(logging, args.log_level),
        log_file=args.log_file,
    )

    logger.info("Starting application")
    # ... rest of application

# Usage:
# python app.py --log-format toon --log-level DEBUG
# python app.py --log-format rich
# AI_AGENT=1 python app.py  # Auto-selects TOON
```

---

## Logger Best Practices

### 1. Logger per Module

```python
# At the top of each module
import logging

logger = logging.getLogger(__name__)

# NOT this:
# logger = logging.getLogger("myapp")  # Too generic
# logger = logging.getLogger()         # Root logger, avoid
```

### 2. Lazy Formatting

Logging is the one place where we avoid interpolated strings

```python
# GOOD: Lazy evaluation (only formats if logged)
logger.debug("Processing %s with %d items", filename, count)

# BAD: Eager evaluation (always creates string)
logger.debug(f"Processing {filename} with {count} items")

# Exception: Use f-strings at INFO level and above (negligible cost)
logger.info(f"User {user_id} logged in")
```

### 3. Exception Logging

```python
# GOOD: Use exception() to include traceback
try:
    risky_operation()
except Exception as e:
    logger.exception("Operation failed")  # Includes traceback

# ACCEPTABLE: Error without traceback
logger.error("Operation failed: %s", str(e))

# BAD: Missing context
logger.error("Error occurred")  # What error? Where?
```

### 4. Log Levels

```python
# DEBUG: Detailed diagnostic info (verbose)
logger.debug("SQL query: SELECT * FROM users WHERE id=%s", user_id)

# INFO: General informational messages
logger.info("User logged in: %s", username)

# WARNING: Unexpected but handled situations
logger.warning("Cache miss for key: %s, fetching from DB", key)

# ERROR: Error conditions that need attention
logger.error("Failed to send email to %s: %s", recipient, error)

# CRITICAL: Severe errors causing shutdown
logger.critical("Database connection pool exhausted, shutting down")
```

### 5. Contextual Information

```python
# GOOD: Include relevant context
logger.error("Payment failed",
    extra={
        "user_id": user.id,
        "payment_id": payment.id,
        "amount": payment.amount,
        "error_code": error.code,
    }
)

# BAD: Generic message
logger.error("Payment failed")
```

### 6. No Secrets in Logs

```python
# GOOD: Redact sensitive data
logger.info("User registered", extra={
    "user_id": user.id,
    "email_domain": user.email.split("@")[1],  # domain only
})

# BAD: Logging secrets
logger.info(f"User password: {password}")  # NEVER DO THIS
logger.debug(f"API key: {api_key}")        # NEVER DO THIS
```

---

## Configuration Files

### logging.yaml (Standard Format)

```yaml
version: 1
disable_existing_loggers: false

formatters:
  standard:
    format: '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

  toon:
    (): __main__.ToonFormatter
    max_msg_length: 15

  json:
    (): pythonjsonlogger.jsonlogger.JsonFormatter
    format: '%(asctime)s %(name)s %(levelname)s %(message)s'

handlers:
  console:
    class: logging.StreamHandler
    level: INFO
    formatter: standard
    stream: ext://sys.stdout

  file:
    class: logging.handlers.RotatingFileHandler
    level: DEBUG
    formatter: json
    filename: logs/app.log
    maxBytes: 10485760  # 10MB
    backupCount: 5

loggers:
  myapp:
    level: DEBUG
    handlers: [console, file]
    propagate: false

root:
  level: INFO
  handlers: [console]
```

### Load YAML Config

```python
import logging
import logging.config
import yaml
from pathlib import Path

def load_logging_config(config_file: str | Path):
    """Load logging configuration from YAML file."""
    with open(config_file) as f:
        config = yaml.safe_load(f)
    logging.config.dictConfig(config)

# Usage
load_logging_config("logging.yaml")
logger = logging.getLogger("myapp")
```

---

## Performance Considerations

### 1. Logging Guards

```python
# For expensive operations in DEBUG logs
if logger.isEnabledFor(logging.DEBUG):
    expensive_data = compute_expensive_debug_info()
    logger.debug("Debug info: %s", expensive_data)
```

### 2. Async Logging

```python
import logging
from logging.handlers import QueueHandler, QueueListener
import queue

def setup_async_logging():
    """Setup async logging to prevent I/O blocking."""
    log_queue = queue.Queue(-1)  # Infinite queue

    # Console handler runs in background thread
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter('%(message)s'))

    # Queue listener processes logs asynchronously
    queue_listener = QueueListener(log_queue, console_handler)
    queue_listener.start()

    # Main logger uses queue handler (non-blocking)
    logger = logging.getLogger()
    logger.addHandler(QueueHandler(log_queue))
    logger.setLevel(logging.INFO)

    return logger, queue_listener

logger, listener = setup_async_logging()

# Remember to stop listener on shutdown
# listener.stop()
```

---

## Testing with Logs

### Capturing Logs in Tests

```python
import logging
import pytest

def test_function_logs_error(caplog):
    """Test that error is logged."""
    with caplog.at_level(logging.ERROR):
        my_function()

    assert "Expected error message" in caplog.text
    assert len(caplog.records) == 1
    assert caplog.records[0].levelname == "ERROR"

def test_structured_logging(caplog):
    """Test structured log fields."""
    logger = structlog.get_logger()
    logger.info("user_login", user_id=123)

    # Parse JSON log
    import json
    log_data = json.loads(caplog.text)
    assert log_data["event"] == "user_login"
    assert log_data["user_id"] == 123
```

---

## Summary Comparison

| Feature | TOON (Agents) | Rich (Humans) | Structured (Systems) |
|---------|---------------|---------------|---------------------|
| **Format** | CSV-like compact | Colorful, pretty | JSON |
| **Token Efficiency** | ✓✓✓ (90% reduction) | ✗ (verbose) | ✓ (compact) |
| **Readability** | ✗ (compressed) | ✓✓✓ (excellent) | ✓ (machine-readable) |
| **Searchable** | ✓ (grep-friendly) | ✗ (colors interfere) | ✓✓✓ (JSON queries) |
| **Tracebacks** | Minimal | Full + locals | Structured |
| **Best For** | AI coding agents | Development | Production monitoring |

**Recommendation**: Use all three based on context:
- Development: **Rich**
- Production: **Structured JSON**
- AI Agents: **TOON**

---
