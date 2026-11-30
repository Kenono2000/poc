# Python Learning and Practice Guide
**Focus:** Production-grade Python 3.11+ coding for bounded, observable, security-enforced enterprise AI workflows.
**Index:** [Tier 0: Language Bedrock](#tier-0-language-bedrock) | [Tier 1: Production Engineering Craft](#tier-1-production-engineering-craft) | [Tier 2: Enterprise AI Workflows](#tier-2-enterprise-ai-workflows) | [Tier 3: Review Lens and Rubric](#tier-3-review-lens-and-rubric) | [Quick-Reference Cheat Sheet](#quick-reference-cheat-sheet) | [Practice Drills](#practice-drills) | [Study Path](#study-path)

## Tier 0: Language Bedrock
*Non-negotiable fundamentals. Every later tier breaks if these are not automatic.*
### 0.1 Variables, Names, and Objects
Python variables are **names bound to objects**, not boxes holding values. Assignment rebinds a name; it never copies. `id()` returns identity; `is` compares identity; `==` compares value.
```python
a = [1, 2, 3]; b = a; b.append(4)   # a and b point to the same list
x = 10; y = x; x = 20               # y stays 10
```
**Trap:** Using `is` for value equality on strings or ints. Use `is` only for `None`, `True`, `False`, and sentinels.
### 0.2 Mutability and Hashability
| Immutable | Mutable |
|---|---|
| `int`, `float`, `str`, `tuple`, `frozenset`, `bytes` | `list`, `dict`, `set`, `bytearray` |
Mutable objects cannot be `dict` keys or `set` members. Immutability enables safe sharing across threads and async tasks.
```python
t = (1, [2, 3]); t[1].append(4)     # tuple binding is immutable, its mutable contents are not
```
**Trap:** Assuming tuples are deeply immutable.
### 0.3 Core Data Structures
| Op | `list` | `dict` / `set` | `collections.deque` |
|---|---|---|---|
| Index / lookup | O(1) | O(1) avg | O(n) |
| Insert / pop end | O(1) amortized | O(1) avg | O(1) |
| Insert / pop front | O(n) | — | O(1) |
| Membership `in` | O(n) | O(1) avg | O(n) |
**Trap:** Using `list` for membership checks inside a loop (O(n^2)). Use `set`. Use `deque` for FIFO queues.
### 0.4 Strings
Strings are immutable Unicode sequences. `+` in a loop is O(n^2); use `"".join(parts)`. Specify `encoding="utf-8"` at I/O boundaries. Use f-strings (`!r` for `repr`, `!s` for `str`).
### 0.5 Control Flow
Falsy values: `False`, `None`, `0`, `0.0`, `""`, `[]`, `{}`, `set()`, `()`. Everything else is truthy. Use `enumerate` and `zip` instead of index loops, `is None` instead of `== None`, and `match` (3.10+) for structural pattern matching. Loop `else` runs only if no `break` occurred.
### 0.6 Functions
Parameters support positional, keyword, `*args`, `**kwargs`, keyword-only (`*`), and positional-only (`/`). Default arguments are evaluated **once** at function definition.
```python
def good(x: int, acc: list[int] | None = None) -> list[int]:
    acc = [] if acc is None else acc
    acc.append(x)
    return acc
```
**Trap:** Mutable default arguments (`def bad(x, acc=[]):`) are shared across all calls.
### 0.7 Scope and Namespaces
Names resolve in **Local -> Enclosing -> Global -> Built-in (LEGB)** order. Assignment in a function makes a name local by default. Use `nonlocal` for enclosing scope and `global` for module scope.
**Trap:** `UnboundLocalError` from reading a variable before assigning to it in the same function.
### 0.8 Comprehensions and Generators
Comprehensions replace manual `append` loops. Generator expressions `(x for x in ...)` and generator functions (`yield`) are lazy, single-use, and constant-memory.
**Trap:** Calling a generator function without iterating it — nothing executes until consumed.
### 0.9 Iteration Protocol
Iterable = `__iter__`; Iterator = `__next__` (raises `StopIteration`). `sorted()` returns a new list; `list.sort()` mutates in place. `zip` stops at the shortest iterable (`itertools.zip_longest` otherwise).
**Trap:** Mutating a `dict` while iterating over it raises `RuntimeError`.
### 0.10 Classes and Objects
`self` is explicit; `__init__` initializes, doesn't construct. `@classmethod` receives `cls`; `@staticmethod` receives nothing. `__repr__` is for developers; `__str__` is for users. Prefer composition; call `super().__init__` when inheriting.
**Trap:** Mutable class attributes shared across all instances.
### 0.11 Exceptions
Catch specific types; never `except Exception: pass`. Use `raise ... from e` to chain root causes. `finally` always runs. `try/except` is not for control flow.
**Trap:** Bare `except:` hides `KeyboardInterrupt` and `SystemExit`.
### 0.12 Modules, Packages, and Imports
Module = `.py` file; package = directory with `__init__.py`. Guard script execution with `if __name__ == "__main__":`. Use `__all__` to declare public APIs.
**Trap:** Circular imports — break with local imports, `TYPE_CHECKING` guards, or restructuring.
### 0.13 File I/O and Context Managers
Always use `with open(..., encoding="utf-8")` so handles close on exception. Custom context managers implement `__enter__`/`__exit__` (`__exit__` returning `True` suppresses exceptions) or `@contextlib.contextmanager`. Use `ExitStack` for dynamic numbers of managers.
### 0.14 Style Checklist
- PEP 8: 4-space indent, `snake_case` functions/vars, `PascalCase` classes, `UPPER_CASE` constants.
- Imports at top: stdlib -> third-party -> local; no wildcard imports.
- No shadowing built-ins (`list`, `dict`, `id`, `type`).
- Type hints and docstrings on public signatures.

## Tier 1: Production Engineering Craft
*Turns correct code into maintainable, reviewable, adoptable code.*
### 1.1 Type System and Data Contracts
Use `Protocol` (structural typing), `TypedDict`, `Literal`, `Generic`/`TypeVar`, `ParamSpec`, `Annotated`, `NewType`, and `StrEnum` so reviewers trust boundaries without reading function bodies.
```python
from __future__ import annotations
from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated, Literal, NewType, Protocol, TypedDict

UserId = NewType("UserId", str)

class AutonomyLevel(StrEnum):
    READ_ONLY = "read_only"
    SUGGEST = "suggest"
    ACT_WITH_APPROVAL = "act_with_approval"
    AUTONOMOUS = "autonomous"

class ToolCallPayload(TypedDict):
    tool: str
    args: dict[str, str]
    requested_by: UserId

class ToolExecutor(Protocol):
    async def execute(self, payload: ToolCallPayload, *, budget_ms: int) -> str: ...

@dataclass(frozen=True, slots=True)
class PolicyDecision:
    allowed: bool
    reason: Literal["ok", "role_denied", "budget_exceeded", "schema_invalid"]

BudgetMs = Annotated[int, "must be > 0 and <= 30_000"]
```
**Trap:** Using bare `str` for roles, modes, or IDs at boundaries — typos pass silently until runtime.
### 1.2 Module and Architecture Hygiene
Keep domain core free of I/O; put adapters at edges; inject dependencies via `Protocol`. Use `pydantic-settings` to fail fast on missing config. Avoid import-time side effects.
```python
from typing import Protocol

class ToolClient(Protocol):
    async def call(self, name: str, args: dict[str, str]) -> str: ...

class Orchestrator:
    def __init__(self, client: ToolClient) -> None:
        self._client = client
```
**Trap:** Instantiating HTTP clients or DB pools at module import time — breaks unit tests and slows cold starts.
### 1.3 Data Handling at Edges
Validation order is a security property: **parse -> validate -> authorize -> execute**. Reject unknown fields with `extra="forbid"`, use frozen models, and resolve paths safely.
```python
from pathlib import Path
from pydantic import BaseModel, ConfigDict, field_validator

class ToolCallPayloadModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    tool: str
    args: dict[str, str]

    @field_validator("tool")
    @classmethod
    def non_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("tool must be non-empty")
        return v

def safe_join(root: Path, user_path: str) -> Path:
    root_resolved = root.resolve()
    p = (root_resolved / user_path).resolve()
    if root_resolved not in p.parents:
        raise ValueError("path traversal detected")
    return p
```
**Trap:** Checking `..` via string matching instead of `.resolve()` — symlinks and encoded paths bypass string checks.
### 1.4 Testing and Verification
Prefer fakes over mocks. Test **boundaries**: denial before side effect, timeout, malformed payload, partial failure. Use `pytest`, `pytest-asyncio`, `parametrize`, `monkeypatch`, `caplog`, and `hypothesis`.
```python
import pytest

@pytest.mark.asyncio
async def test_denied_before_side_effect(monkeypatch):
    calls: list[str] = []
    async def fake_execute(payload, *, budget_ms: int) -> str:
        calls.append(payload["tool"])
        return "ok"
    monkeypatch.setattr(tool, "execute", fake_execute)
    with pytest.raises(PermissionError):
        await execute_tool(payload, role=Role.VIEWER, autonomy=AutonomyLevel.AUTONOMOUS)
    assert calls == []
```
**Trap:** Testing only the happy path with `MagicMock` — hides contract mismatches and side-effect ordering bugs.
### 1.5 Python Internals
Know the GIL (CPU-bound vs I/O-bound), late-binding closures (`[lambda i=i: i for i in range(3)]`), `__eq__`/`__hash__` contracts, and `ExceptionGroup` / `except*` (3.11+).
```python
try:
    raise ExceptionGroup("batch", [ValueError("a"), TimeoutError("b")])
except* TimeoutError as eg:
    ...  # handles only the TimeoutError subgroup
```
### 1.6 Performance and Resource Discipline
Profile before optimizing (`cProfile`, `py-spy`, `tracemalloc`). Bound all caches (`functools.lru_cache(maxsize=1024)`, TTL caches, `WeakValueDictionary`). Use `__slots__` and generators for memory efficiency.
**Trap:** Unbounded `@functools.cache` on user-supplied inputs causes OOM in long-running services.

## Tier 2: Enterprise AI Workflows
*The differentiator for senior/principal enterprise AI roles.*
### 2.1 Async and Concurrency
Use `asyncio.TaskGroup` (3.11+) for structured concurrency, `asyncio.timeout` for deadlines, and `asyncio.Semaphore` for concurrency caps. Offload blocking sync calls with `asyncio.to_thread`.
```python
import asyncio
from collections.abc import Awaitable, Callable

async def bounded_fanout[T](
    items: list[T],
    fn: Callable[[T], Awaitable[str]],
    *,
    max_concurrency: int = 8,
    deadline_s: float = 5.0,
) -> list[str]:
    sem = asyncio.Semaphore(max_concurrency)
    async def one(item: T) -> str:
        async with sem:
            return await fn(item)
    async with asyncio.timeout(deadline_s):
        async with asyncio.TaskGroup() as tg:
            tasks = [tg.create_task(one(i)) for i in items]
    return [t.result() for t in tasks if not t.cancelled()]
```
**Trap:** Fire-and-forget `asyncio.create_task()` without holding references — tasks can be garbage-collected mid-flight and exceptions go unobserved.
### 2.2 Failure, Retry, and Budget Boundaries
Distinguish `TransientError` from `TerminalError`. Enforce wall-clock deadlines and step/cost budgets **before** external calls. Use exponential backoff with jitter.
```python
import asyncio, random, time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

class TransientError(Exception): ...
class TerminalError(Exception): ...

@dataclass
class Budget:
    max_attempts: int = 3
    max_wall_s: float = 10.0
    deadline: float = 0.0

async def call_with_retry[T](fn: Callable[[], Awaitable[T]], budget: Budget) -> T:
    budget.deadline = time.monotonic() + budget.max_wall_s
    for attempt in range(1, budget.max_attempts + 1):
        remaining = budget.deadline - time.monotonic()
        if remaining <= 0:
            raise TerminalError("deadline exceeded")
        try:
            async with asyncio.timeout(remaining):
                return await fn()
        except TransientError:
            if attempt == budget.max_attempts:
                raise
            await asyncio.sleep(min(2**attempt * 0.1 + random.random() * 0.05, remaining))
    raise TerminalError("unreachable")
```
**Trap:** Retrying `TerminalError` (e.g., 400 Bad Request, 403 Forbidden) or retrying without jitter (thundering herd).
### 2.3 Security and Policy Enforcement
Fail closed: anything not explicitly allowed is denied. Authorize **before** side effects, emit structured audit events on denial, and redact secrets.
```python
from enum import StrEnum

class Role(StrEnum):
    VIEWER = "viewer"
    OPERATOR = "operator"
    ADMIN = "admin"

_CAPABILITIES: dict[Role, frozenset[str]] = {
    Role.VIEWER: frozenset({"read"}),
    Role.OPERATOR: frozenset({"read", "execute_approved"}),
    Role.ADMIN: frozenset({"read", "execute_approved", "execute_autonomous"}),
}

def authorize(role: Role, action: str, autonomy: AutonomyLevel) -> PolicyDecision:
    if action not in _CAPABILITIES.get(role, frozenset()):
        return PolicyDecision(allowed=False, reason="role_denied")
    if autonomy is AutonomyLevel.AUTONOMOUS and role is not Role.ADMIN:
        return PolicyDecision(allowed=False, reason="role_denied")
    return PolicyDecision(allowed=True, reason="ok")
```
**Trap:** Default-allow policies or authorizing *after* a tool call has already mutated state.
### 2.4 Observability
Use `contextvars` to propagate `request_id`/tenant context across async boundaries, structured JSON logging, and a `RedactionFilter` to strip secrets before emission.
```python
import contextvars, json, logging

request_id: contextvars.ContextVar[str] = contextvars.ContextVar("request_id", default="-")

class JsonFormatter(logging.Formatter):
    def format(self, r: logging.LogRecord) -> str:
        return json.dumps({
            "level": r.levelname,
            "msg": r.getMessage(),
            "request_id": request_id.get(),
            **getattr(r, "extra_fields", {}),
        })

class RedactionFilter(logging.Filter):
    SECRETS = ("api_key", "token", "password")
    def filter(self, r: logging.LogRecord) -> bool:
        for k in list(getattr(r, "extra_fields", {})):
            if any(s in k.lower() for s in self.SECRETS):
                r.extra_fields[k] = "***"
        return True
```
**Trap:** Logging raw payloads or `extra` dicts without a redaction filter — leaks API keys and PII into log aggregators.

## Tier 3: Review Lens and Rubric
Self-score every solution against these eight dimensions before requesting review:
| Dimension | Question | Key Construct |
|---|---|---|
| **Boundaries** | Timeouts, budgets, concurrency caps, step limits? | `asyncio.timeout`, `Semaphore` |
| **Contracts** | Typed, validated, unknown fields rejected? | `pydantic` `extra="forbid"`, `TypedDict` |
| **Failure** | Retryable vs terminal? Idempotent? Partial handled? | `raise ... from`, backoff |
| **Security** | Fail-closed check before side effects? Secrets redacted? | `authorize()` before `execute()` |
| **Observability** | Failed run reconstructable from logs/traces? | JSON logs, `contextvars` |
| **Resources** | No leaked tasks/connections/handles on any path? | `with`, `TaskGroup`, `finally` |
| **Tests** | Denial, timeout, malformed input, partial failure covered? | `pytest.raises`, fakes |
| **Maintainability** | Teammate adopts without questions? | `Protocol`, docstrings |

## Quick-Reference Cheat Sheet
| Area | Use This | Avoid This |
|---|---|---|
| **Concurrency** | `asyncio.TaskGroup` + `Semaphore` | Unbounded `asyncio.gather` / fire-and-forget |
| **Timeouts** | `asyncio.timeout(s)` | Unbounded `await` calls |
| **Blocking I/O in async** | `asyncio.to_thread(fn)` | Calling `requests.get` / `time.sleep` in loop |
| **Validation** | `BaseModel(extra="forbid", frozen=True)` | Manual `dict.get()` chains |
| **Interfaces** | `typing.Protocol` | Concrete class coupling |
| **Path safety** | `root.resolve() in p.resolve().parents` | `".." not in path` string check |
| **Testing** | In-memory fakes + `pytest.mark.parametrize` | Over-mocking with `MagicMock` |

## Practice Drills
Work through one drill at a time. Run `pytest -v` and `python -m ruff check --select E,W,F,I,B,S <file>` after each drill, then self-score against the Tier 3 rubric.
### Drill 1 (Tier 0): Safe Config Loader and Deduped Word Counter
- **Task:** Write a CLI-ready module that reads a UTF-8 text file via `with open`, counts word frequencies using a `dict`, and filters out stop-words using a `set` (O(1) lookup).
- **Acceptance:** Type hints on all public functions, `if __name__ == "__main__":` guard, and `pytest` tests for missing files (`FileNotFoundError`), empty input, and stop-word filtering.
### Drill 2 (Tier 1): Strict Edge Validator and Path Guard
- **Task:** Build a `ToolRequest` Pydantic model (`extra="forbid"`, `frozen=True`) that validates a non-empty tool name, `dict[str, str]` args, and a relative file path. Implement `safe_join(root, path)` to reject `..` traversal.
- **Acceptance:** `@pytest.mark.parametrize` tests proving unknown fields, empty tool names, and traversal attempts (`../secret.txt`) all raise `ValidationError` or `ValueError`.
### Drill 3 (Tier 2): Bounded Async Fan-Out with Retry
- **Task:** Implement `fetch_all(urls, client, *, max_concurrency=4, max_attempts=3, deadline_s=5.0)` using `TaskGroup`, `Semaphore`, `asyncio.timeout`, and exponential backoff with jitter on `TransientError` only.
- **Acceptance:** In-memory fake client tests proving: (a) concurrency never exceeds `max_concurrency`, (b) `TransientError` retries up to `max_attempts`, (c) `TerminalError` fails immediately, and (d) `deadline_s` raises `TimeoutError`/`TerminalError`.
### Drill 4 (Capstone — Tiers 0 to 3): Governed AI Tool Orchestrator
- **Task:** Combine everything into a single module:
  1. **Contracts:** `Role`, `AutonomyLevel`, `ToolCallPayloadModel` (`extra="forbid"`), and `ToolExecutor` `Protocol`.
  2. **Security:** Fail-closed `authorize()` check *before* any tool execution; emit an audit log on denial.
  3. **Resilience:** `Semaphore` concurrency cap + per-call `asyncio.timeout` + retry on `TransientError` within a wall-clock `Budget`.
  4. **Observability:** `contextvars` `request_id`, JSON formatter, and `RedactionFilter` stripping `api_key`/`token`/`password`.
- **Acceptance:** `pytest` suite proving: (a) unauthorized calls never invoke `ToolExecutor`, (b) timeouts raise `TerminalError`, (c) unknown payload fields fail validation, and (d) secrets are redacted in `caplog`.

## Study Path
| Phase | Tier | Topics | Interview Yield |
|---|---|---|---|
| **1** | 0 | 0.1–0.5 (names, mutability, structures, strings, control flow) | Foundation — bugs trace here |
| **2** | 0 | 0.6–0.9 (functions, scope, comprehensions, iteration) | Idiomatic fluency |
| **3** | 0 | 0.10–0.14 (classes, exceptions, modules, I/O, style) | Correctness and resource safety |
| **4** | 1 | 1.1–1.3 (types, architecture, edge contracts) | Reviewable code |
| **5** | 1 | 1.4–1.6 (testing, internals, performance) | Proof and depth |
| **6** | 2 | 2.1–2.2 (async, failure/retry) | **Highest yield** |
| **7** | 2 | 2.3–2.4 (security, observability) | **Differentiator** |
| **8** | 3 | Rubric self-scoring + capstone drill | Production bar |
