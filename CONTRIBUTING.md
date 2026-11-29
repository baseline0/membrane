# Contributing to Membrane (Malta)

Welcome to the Membrane project! We appreciate contributions to P-system modeling, quantum-inspired optimization algorithms, benchmark suites, and documentation.

---

## 1. Developer Setup

### Prerequisites
- **Python**: `>=3.13`
- **uv**: Fast, deterministic package manager (`curl -LsSf https://astral.sh/uv/install.sh | sh`)
- **just**: Command runner (`cargo install just` or system package manager)
- **C Compiler (gcc/g++)**: Required to build the CEC2017 benchmark shared library

### Initial Setup

```bash
# Clone the repository
git clone https://github.com/baseline0/membrane.git
cd membrane

# Install dependencies using pinned uv lockfile
uv sync --frozen --dev

# Install pre-commit hooks
just pre-commit-install

# Build the local CEC2017 C library stub
just build-cec2017
```

---

## 2. Standard `just` Recipes

Always interact with the repository using `just` recipes rather than ad-hoc shell commands:

| Recipe | Description | Command Executed |
|---|---|---|
| `just install` | Synchronize virtual environment | `uv sync --frozen --dev` |
| `just test` | Run unit and integration tests | `just test-unit test-integration` |
| `just check` | Lint code and enforce Pyright ratchet | `uv run ruff check src tests && fleet ratchet --action check` |
| `just fmt` | Auto-format and fix Python code | `ruff format` and `ruff check --fix` |
| `just ci` | Full local gate validation | `just fmt-check && just check && just test` |
| `just build-cec2017` | Build the tracked CEC2017 stub; real library only with `CEC2017_SRC` | `gcc` from the tracked stub by default |
| `just bench-example` | Run 10D benchmark demo on subset | `BENCH_OUT_DIR=scratch/bench uv run python -m benchmarks.run_example 3 5 10` |

---

## 3. Architecture & Layer Separation

The codebase is organized into modular packages with strict architectural separation:

- **`src/malta`**: Core P-system simulation engines, multisets, and rule execution semantics. The implemented v1 engine is `src/malta/psystem/` (see `docs/psystems/SPEC-v1.md`); `src/malta/jax_engine/` is an opt-in continuous/ODE relaxation sandbox, not v1 semantics and not part of the benchmark receipt path.
- **`src/cyprus`**: Cyprus domain-specific language (DSL) grammar, lexer, AST, and parser.
- **`src/benchmarks`**: CEC2017 benchmark suites, baseline comparison algorithms (GA, PSO), metrics collection, and reproducibility manifests.

### Architectural Invariant
Layer boundaries are strictly enforced via `import-linter`:
- `malta` never imports `benchmarks`.
- `cyprus` never imports `malta` or `benchmarks`.

---

## 4. Code Standards & Pre-Commit Gates

Before opening a pull request or committing changes:

1. **Format Code**: Run `just fmt` to ensure clean code formatting.
2. **Lint & Type Check**: Run `just check` to verify zero Ruff linter errors and ensure Pyright type ratchet baseline is maintained.
3. **Execute Tests**: Run `just test` to verify the unit and integration gates pass.
4. **Git Commit Discipline**:
   - Follow conventional commit messages (e.g. `feat(...)`, `fix(...)`, `docs(...)`).
   - **Rule COMMIT_NO_ATTRIBUTION**: Never append `Co-Authored-By` or AI attribution trailers to git commit messages.

---

## 5. Documentation & Interactive Doctests

Tutorials and guides in `docs/` must contain executable Python doctests demonstrating features. Run doctests to verify documentation accuracy:

```bash
uv run python -m doctest docs/tutorial.md
```
