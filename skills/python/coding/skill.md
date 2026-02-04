---
skill_name: python_coding_guidelines
version: 1.0.0
tags: [style, architecture, type-safety, token-optimization]
---
# Python Coding Guidelines

## Signal-to-Noise & Token Efficiency

- **Boilerplate Minimization:** Favor `dataclasses` or `namedtuples` over manual `__init__` methods.
- **Comprehensions:** Use list, set, and dict comprehensions for simple transformations. Avoid nested comprehensions to maintain clarity.
- **Context Managers:** Use `with` blocks to handle resource lifecycle explicitly without verbose `try/finally` blocks.

---

## Logic Compression (Expressions > Statements)

Maximize "work-per-token" by preferring expressions over verbose control flow, but maintain readability.

| Pattern | Verbose | Dense |
|---------|---------|-------|
| **Conditional Assignment** | `if x:\n    a = y\nelse:\n    a = z` | `a = y if x else z` |
| **Filtering** | `r = []\nfor x in l:\n    if c(x):\n        r.append(x)` | `r = [x for x in l if c(x)]` |
| **Walrus Capture** | `res = call()\nif res:\n    use(res)` | `if (res := call()): use(res)` |
| **Default Coalescing** | `if not val:\n    val = "default"` | `val = val or "default"` |
| **Dispatch** | Deep `if-elif-else` trees | `match-case` (3.10+) or dispatch dicts |

**⚠️ Balance Point:** Use comprehensions for simple transforms. For complex logic (>2 conditions, multiple operations), prefer explicit loops with clear variable names.

---

## Type Hints (Abstract over Concrete)

Always use the most general type possible to maximize flexibility and semantic signal.

- **Inputs:** Use `Mapping` instead of `dict`, and `Sequence` or `Iterable` instead of `list`.
- **Outputs:** Be specific about return types (e.g., `list[int]` for concrete results).
- **Modern Syntax:** Use `| None` (Python 3.10+) instead of `Optional[]` to save tokens.

---

## Type-Encoded Constraints

Use types as runtime contracts to reduce validation code and prevent LLM hallucinations.

```python
from typing import Annotated, Literal, Protocol, TypedDict
from pydantic import validate_call, Field

# Protocol for structural subtyping (no inheritance needed)
class Worker(Protocol):
    def execute(self, task: str) -> bool: ...

# Strict return shapes prevent schema hallucination
class TaskResult(TypedDict):
    id: int
    status: Literal["ok", "err"]  # Prevents invalid status strings
    details: str

# Runtime validation with constrained inputs
@validate_call
def process(
    mode: Literal["fast", "safe"],  # Only these values allowed
    priority: Annotated[int, Field(ge=1, le=10)],  # 1-10 range enforced
    worker: Worker
) -> TaskResult:
    ...
```

**Key Patterns:**

- **`Literal`**: Lock down config/enum values
- **`Protocol`**: Define interfaces without inheritance
- **`Annotated` + `Field`**: Embed constraints (ranges, regex, length)
- **`TypedDict`**: Enforce exact dictionary schemas
- **`@validate_call`**: Add runtime checks to functions

---

## Functional Intent & Decorators

Use decorators to extract cross-cutting concerns (logging, validation, timing) away from core logic.

- **Custom Decorators:** Wrap repetitive logic (e.g., `@retry`, `@validate_schema`) to maximize intent.
- **Standard Library:** Utilize `@property`, `@classmethod`, and `@cached_property` to signal behavior without extra code.

---

## Explicit Naming vs. Docstrings

- **Self-Documenting Code:** Function and parameter names must be explicit. If the "how" is clear from the name, omit the docstring to save context tokens.
- **Docstring Policy:** Reserve docstrings only for complex algorithmic "whys" or architectural notes.

---

## Formatting

- **Tooling:** Use `ruff` for formatting and linting.
- **Settings:** Adhere to `ruff` default settings to ensure environment consistency.

---

## Object Geometry & State

Design data structures to minimize memory, prevent mutation bugs, and reduce token consumption.

```python
from dataclasses import dataclass

@dataclass(slots=True, frozen=True)
class Config:
    """
    slots=True: Prevents attribute hallucination (no dynamic attrs)
    frozen=True: Immutable—prevents spooky-action bugs
    """
    api_key: str
    timeout: int = 30

# Custom formatting for ultra-dense debugging
@dataclass(slots=True)
class Node:
    id: int
    children: list['Node']

    def __format__(self, spec: str) -> str:
        if spec == 't':  # TOON format: ultra-compressed
            return f"N{self.id}[{len(self.children)}]"
        return str(self)

# Usage: f"{node:t}" → "N42[3]"
```

**Guidelines:**

- Always use `slots=True` for dataclasses (prevents dynamic attributes)
- Use `frozen=True` for configuration/immutable data
- Implement `__format__` with `'t'` spec for debug-friendly representations

---

## Functional Dispatch

Replace branching logic with data structures to eliminate drift and improve testability.

```python
# ❌ Control-flow heavy
def handle(cmd: str, x: int, y: int) -> int:
    if cmd == "add":
        return x + y
    elif cmd == "sub":
        return x - y
    elif cmd == "mul":
        return x * y
    else:
        raise ValueError(f"Unknown: {cmd}")

# ✅ Dispatch table
from typing import Callable

OPS: dict[str, Callable[[int, int], int]] = {
    "add": lambda x, y: x + y,
    "sub": lambda x, y: x - y,
    "mul": lambda x, y: x * y,
}

def handle(cmd: str, x: int, y: int) -> int:
    if op := OPS.get(cmd):
        return op(x, y)
    raise ValueError(f"Unknown: {cmd}")
```

**When to use:**

- 3+ branches with similar structure
- Extensible behavior (easy to add new operations)
- Testable logic (each operation is isolated)

---

## Error Handling as Data Flow

Treat errors as values, not exceptions, when feasible. This makes control flow explicit and reduces hidden state.

```python
from typing import TypedDict, Literal

# ❌ Exception-based (hidden control flow)
def fetch_user(id: int) -> dict:
    if id < 0:
        raise ValueError("Invalid ID")
    user = db.get(id)
    if not user:
        raise NotFoundError("User not found")
    return user

# ✅ Result type (explicit control flow)
from dataclasses import dataclass
from typing import Generic, TypeVar, Union, Callable, Any
from pydantic import validate_call

T = TypeVar("T")
E = TypeVar("E")
U = TypeVar("U")

@dataclass(frozen=True, slots=True)
class Ok(Generic[T]):
    """
    Using dataclass + slots for maximum memory efficiency and speed.
    Unlike Pydantic models, these have almost zero overhead during internal logic.
    """
    value: T

    def is_ok(self) -> bool: return True
    def is_err(self) -> bool: return False
    def unwrap(self) -> T: return self.value
    def unwrap_or(self, _default: T) -> T: return self.value

    def map(self, op: Callable[[T], U]) -> 'Ok[U]':
        return Ok(op(self.value))

@dataclass(frozen=True, slots=True)
class Err(Generic[E]):
    error: E

    def is_ok(self) -> bool: return False
    def is_err(self) -> bool: return True
    def unwrap(self) -> Any: raise ValueError(f"Unwrapped an Err: {self.error}")
    def unwrap_or(self, default: T) -> T: return default
    def map(self, _op: Any) -> 'Err[E]': return self

type Result[T, E = str] = Union[Ok[T], Err[E]]



def fetch_user(id: int) -> Result:
    if id < 0:
        return Err(error="Invalid ID")
    if not (user := db.get(id)):
        return Err(error="User not found")
    return Ok(value=user)

# Pattern matching for consumption
match fetch_user(42):
    case Ok(user):
        print(user)
    case Err(msg):
        log_error(msg)
```

**Guidelines:**

- Use exception-based errors for **programmer errors** (bugs, contract violations)
- Use result types for **domain errors** (user not found, validation failures)
- Never use exceptions for control flow in normal operations

---

## Dependency Injection via Protocols

Avoid tight coupling by injecting dependencies through protocol interfaces.

```python
from typing import Protocol

# Define interface, not implementation
class Storage(Protocol):
    def save(self, key: str, value: str) -> bool: ...
    def load(self, key: str) -> str | None: ...

# Concrete implementations
class FileStorage:
    def save(self, key: str, value: str) -> bool:
        # File I/O
        return True

    def load(self, key: str) -> str | None:
        # File I/O
        return "data"

class MemoryStorage:
    def __init__(self):
        self._data: dict[str, str] = {}

    def save(self, key: str, value: str) -> bool:
        self._data[key] = value
        return True

    def load(self, key: str) -> str | None:
        return self._data.get(key)

# Function depends on interface, not concrete type
def process_data(storage: Storage, key: str) -> str | None:
    if data := storage.load(key):
        return data.upper()
    return None

# Both work without modification
process_data(FileStorage(), "key1")
process_data(MemoryStorage(), "key2")
```

**Benefits:**

- Easy testing (inject mock implementations)
- No inheritance required
- Clear contracts

---

## Namespace Hygiene

Control what LLMs can "see" and minimize surface area for hallucination.

```python
# module.py

# ✅ Explicit public API
__all__ = ["process_data", "Config", "Result"]

# Public
def process_data(x: int) -> int:
    return _internal_transform(x) * 2

# Private (not in __all__)
def _internal_transform(x: int) -> int:
    return x + 1

# Private constant
_DEFAULT_TIMEOUT = 30

# Public
class Config:
    timeout: int = _DEFAULT_TIMEOUT
```

**Rules:**

- Use `__all__` in every module
- Prefix private functions/variables with `_`
- Keep `__all__` at the top of the file
- Only expose what users actually need

---

## Composition Over Inheritance

Prefer composing small, focused classes over deep inheritance hierarchies.

```python
# ❌ Deep inheritance (fragile, hard to understand)
class Animal:
    def move(self): ...

class Mammal(Animal):
    def feed_young(self): ...

class Dog(Mammal):
    def bark(self): ...

class GuideDog(Dog):
    def guide(self): ...

# ✅ Composition (flexible, clear)
from dataclasses import dataclass

@dataclass(slots=True)
class Movement:
    speed: int
    def execute(self): ...

@dataclass(slots=True)
class Vocalization:
    sound: str
    def execute(self): ...

@dataclass(slots=True)
class Guidance:
    target: str
    def execute(self): ...

@dataclass(slots=True)
class GuideDog:
    movement: Movement
    vocalization: Vocalization
    guidance: Guidance
```

**Guidelines:**

- Max 1 level of inheritance (2 if absolutely necessary)
- Prefer `Protocol` for interface definitions
- Use composition for behavior combination

---

## Exhaustive Pattern Matching

Use `match-case` with type narrowing to eliminate unhandled cases.

```python
from typing import Literal

Status = Literal["pending", "running", "done", "failed"]

def handle_status(status: Status) -> str:
    match status:
        case "pending":
            return "Waiting to start"
        case "running":
            return "In progress"
        case "done":
            return "Completed"
        case "failed":
            return "Error occurred"
        case _:  # This will never execute with Literal, but provides safety
            raise ValueError(f"Unknown status: {status}")

# With union types
from typing import TypedDict

class User(TypedDict):
    type: Literal["user"]
    name: str

class Admin(TypedDict):
    type: Literal["admin"]
    name: str
    permissions: list[str]

Account = User | Admin

def greet(account: Account) -> str:
    match account:
        case {"type": "user", "name": name}:
            return f"Hello {name}"
        case {"type": "admin", "name": name, "permissions": perms}:
            return f"Hello Admin {name} ({len(perms)} permissions)"
```

**Benefits:**

- Compiler catches missing cases
- Self-documenting control flow
- Type narrowing in each branch

---

## Immutable Collections

Use immutable types to prevent accidental mutations and make data flow explicit.

```python
from typing import Sequence, Mapping, FrozenSet

# ❌ Mutable (caller can modify)
def process(items: list[int]) -> list[int]:
    items.append(0)  # Side effect!
    return items

# ✅ Immutable contract
def process(items: Sequence[int]) -> tuple[int, ...]:
    return (*items, 0)  # Returns new tuple

# For dictionaries
def merge(a: Mapping[str, int], b: Mapping[str, int]) -> dict[str, int]:
    return {**a, **b}  # New dict, originals unchanged

# For sets
def combine(a: FrozenSet[str], b: FrozenSet[str]) -> FrozenSet[str]:
    return a | b
```

**Guidelines:**

- Use `Sequence` instead of `list` for read-only parameters
- Use `Mapping` instead of `dict` for read-only parameters
- Return concrete immutable types (`tuple`, `frozenset`) when possible
- Use `frozenset` over `set` for hashable collections

---

## Context Managers for Resource Safety

Always use context managers for resources. Make custom resources context-aware.

```python
from contextlib import contextmanager
from typing import Iterator

# ✅ Built-in resource handling
def process_file(path: str) -> str:
    with open(path) as f:
        return f.read().upper()

# ✅ Custom context manager
@contextmanager
def acquire_lock(resource: str) -> Iterator[None]:
    print(f"Acquiring {resource}")
    try:
        yield
    finally:
        print(f"Releasing {resource}")

with acquire_lock("database"):
    # Do work

# ✅ Class-based context manager
class Transaction:
    def __enter__(self):
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            self.commit()
        else:
            self.rollback()
        return False

    def start(self): ...
    def commit(self): ...
    def rollback(self): ...
```

---

## Implementation Checklist

### **Syntax Economy**

- [ ] Use comprehensions for simple transforms (`[x*2 for x in nums if x > 0]`)
- [ ] Use walrus operator `:=` to capture and test (`if (m := pattern.match(s)):`)
- [ ] Use `or` for defaults (`name = input_name or "default"`)
- [ ] Use `match-case` (3.10+) for complex branching

### **Type Safety**

- [ ] All public functions have type hints
- [ ] Use `Literal` for fixed string/enum values
- [ ] Use `TypedDict` for structured dictionaries
- [ ] Use `@validate_call` for runtime validation on critical functions
- [ ] Use `Protocol` for interface definitions

### **State Management**

- [ ] Use `@dataclass(slots=True, frozen=True)` for config/immutable data
- [ ] Define `__all__` to control public API surface
- [ ] Implement `__format__` for domain objects (support `'t'` spec)
- [ ] Prefer composition over inheritance

### **Error Handling**

- [ ] Use result types for domain errors
- [ ] Use exceptions only for programmer errors
- [ ] Always use context managers for resources

### **Documentation Strategy**

- [ ] **Type hints are documentation**—don't repeat them in docstrings
- [ ] Use docstrings only for non-obvious behavior or complex algorithms
- [ ] Use `#` comments for "why" not "what"
- [ ] Rely on expressive names: `user_requests_by_date` > `data`

---

## Anti-Patterns to Avoid

| ❌ Don't | ✅ Do |
|----------|-------|
| `result = None\nif condition:\n    result = value` | `result = value if condition else None` |
| 50-line docstring explaining obvious code | Type hints + 1-line summary |
| `class Config:\n    def __init__(self): ...` (mutable) | `@dataclass(frozen=True)\nclass Config: ...` |
| Deep inheritance hierarchies | `Protocol` for interfaces + composition |
| `if x == "a" or x == "b" or x == "c":` | `if x in {"a", "b", "c"}:` |
| `list[dict]` for structured data | `list[TypedDict]` with explicit schema |
| Exceptions for control flow | Result types for domain errors |
| `def process(data: list):` | `def process(data: Sequence[int]):` |
| Global mutable state | Dependency injection via protocols |

---

## Example: Before & After

```python
# ❌ BEFORE: Verbose, untyped, error-prone
def process_request(request_type, data, config):
    """Process a request."""
    if request_type == "upload":
        if data is None:
            return {"error": "No data"}
        result = upload_file(data, config)
        return result
    elif request_type == "delete":
        result = delete_file(data, config)
        return result
    else:
        return {"error": "Unknown type"}

# ✅ AFTER: Dense, type-safe, clear
from typing import Literal, TypedDict
from pydantic import validate_call
from dataclasses import dataclass

@dataclass(slots=True, frozen=True)
class Config:
    api_key: str
    timeout: int = 30

class Success(TypedDict):
    status: Literal["ok"]
    message: str

class Failure(TypedDict):
    status: Literal["error"]
    message: str

Result = Success | Failure

def upload_file(data: str, config: Config) -> Result:
    # Implementation
    return {"status": "ok", "message": "Uploaded"}

def delete_file(data: str | None, config: Config) -> Result:
    # Implementation
    return {"status": "ok", "message": "Deleted"}

HANDLERS = {
    "upload": lambda d, c: upload_file(d, c) if d else {"status": "error", "message": "No data"},
    "delete": delete_file,
}

@validate_call
def process_request(
    request_type: Literal["upload", "delete"],
    data: str | None,
    config: Config
) -> Result:
    return HANDLERS[request_type](data, config)
```

---
