# Albus — Research & Experimentation

This directory serves as Albus's research and experimentation workspace for
exploring computer science fundamentals, software engineering, intelligent
application architecture, generative AI, agentic systems, and infrastructure.

It contains Jupyter notebooks, proofs of concept (POCs), technology comparisons,
and technical findings that inform the design and development of Albus.

Research code is experimental and remains independent of the production backend.

---

## Directory Structure

```plaintext
research/
├── README.md
├── pyproject.toml
├── uv.lock
├── .python-version
│
├── frameworks/
│
├── experiments/
│   ├── computer_science/
│   ├── software_engineering/
│   ├── backend_engineering/
│   ├── data_engineering/
│   ├── machine_learning/
│   ├── generative_ai/
│   ├── information_retrieval/
│   ├── rag/
│   ├── agentic_ai/
│   ├── intelligent_applications/
│   ├── system_design/
│   ├── security/
│   ├── observability/
│   ├── infrastructure/
│   ├── cloud/
│   └── integrations/
│
├── comparisons/
├── findings/
└── templates/
```

### Directory Responsibilities

| Directory | Description |
|---|---|
| `frameworks/` | Exploration of third-party libraries and frameworks. |
| `experiments/` | Concept exploration, technical experiments, and proofs of concept. |
| `comparisons/` | Comparative studies of technologies, frameworks, and architectural approaches. |
| `findings/` | Research conclusions, technical observations, and recommendations. |
| `templates/` | Reusable notebook and research documentation templates. |

Additional subdirectories may be introduced as research progresses.

---

## Setup & Usage

The research workspace uses [uv](https://docs.astral.sh/uv/) for Python
environment and dependency management.

The research environment is independent of Albus's production backend
environment.

### *Prerequisites*

- **Git** — Required to clone the repository.
- **[uv](https://docs.astral.sh/uv/)** — Required for Python environment and dependency management.

Python 3.13 is managed automatically by uv and does not need to be installed
separately.

### *1. Navigate to the Research Directory*

From the root of the Albus repository:

```bash
cd research
```

### *2. Set Up the Research Environment*

The research workspace includes a preconfigured `pyproject.toml` containing
the required research and development dependencies.

Synchronize the environment using:

```bash
uv sync
```

This command automatically:

- Downloads the required Python version if it is not already available.
- Creates the research virtual environment (`.venv/`).
- Generates or updates the dependency lockfile (`uv.lock`).
- Installs all research and development dependencies, including JupyterLab.

If `uv.lock` already exists, use the following command to reproduce the
locked environment without modifying the lockfile:

```bash
uv sync --locked
```

The research environment is independent of Albus's production backend
environment.

### *3. Launch JupyterLab*

Start JupyterLab using:

```bash
uv run jupyter lab
```

Alternatively, configure the Python interpreter located at
`research/.venv/bin/python` within your preferred IDE, such as PyCharm
or Visual Studio Code.

On Windows, when running outside WSL, the interpreter is located at
`research/.venv/Scripts/python.exe`.

### *4. Manage Research Dependencies*

The initial research dependencies are defined in `pyproject.toml`.

Additional dependencies can be installed as required:

```bash
uv add <package-name>
```

For example:

```bash
uv add scikit-learn
uv add sqlalchemy asyncpg
uv add boto3
```

Development-specific dependencies can be installed using:

```bash
uv add --dev <package-name>
```

To remove an existing dependency:

```bash
uv remove <package-name>
```

To upgrade all locked dependencies:

```bash
uv lock --upgrade
uv sync
```

Always commit changes to both `pyproject.toml` and `uv.lock` to maintain
environment reproducibility.

Avoid installing unnecessary or framework-specific dependencies into the
shared research environment.

### *5. Execute Python Scripts*

Python scripts can be executed directly within the research environment:

```bash
uv run python path/to/script.py
```

### *6. Development & Code Quality*

The research environment includes tools for linting, formatting, static
type checking, testing, and dependency security auditing.

```bash
# Lint Python scripts and notebooks
uv run ruff check .

# Automatically fix supported linting issues
uv run ruff check . --fix

# Format Python scripts and notebooks
uv run ruff format .

# Perform static type checking
uv run pyright

# Execute research tests
uv run pytest

# Audit installed dependencies
uv run pip-audit
```

---

## *Isolated Framework Environments*

Individual frameworks may require incompatible Python versions, heavyweight
dependencies, or framework-specific configurations.

In such cases, create an independent uv project within the corresponding
framework directory to avoid introducing dependency conflicts into the
shared research environment.

For example, to create an isolated LangGraph research environment, run the
following commands from the `research/` directory:

```bash
mkdir -p frameworks/langgraph
cd frameworks/langgraph

uv init --bare --python 3.13
uv python pin 3.13

uv add langgraph
uv add --dev jupyterlab ipykernel

mkdir -p notebooks

uv run jupyter lab
```

The resulting framework directory will have the following structure:

```plaintext
frameworks/langgraph/
├── .venv/
├── .python-version
├── pyproject.toml
├── uv.lock
├── README.md
├── notebooks/
└── findings.md
```

Each isolated research project maintains its own:

- Python version (`.python-version`)
- Dependency configuration (`pyproject.toml`)
- Dependency lockfile (`uv.lock`)
- Virtual environment (`.venv/`)
- Research notebooks and documentation

For an existing framework research project, simply navigate to its
directory and synchronize its environment:

```bash
cd frameworks/langgraph
uv sync --locked
uv run jupyter lab
```

Use a different Python version when required by the framework.

Commit dependency configurations, lockfiles, notebooks, and research
documentation, but never commit virtual environments, credentials,
or temporary experiment artifacts.

Production backend dependencies must remain independent of all research
environments.

---

## Research Guidelines

- Organize notebooks by research topic or framework.
- Use numbered, descriptive notebook filenames.
- Document objectives, methodology, results, and conclusions.
- Record relevant dependency versions and configuration details.
- Use synthetic or publicly available datasets.
- Never commit credentials, secrets, or confidential data.
- Retain only meaningful and sanitized notebook outputs.
- Document findings and their implications for Albus.
- Refactor validated POCs into production packages with appropriate tests.
- Keep production code independent of the research directory.

### Notebook Naming Convention

```plaintext
01_getting_started.ipynb
02_concept_exploration.ipynb
03_implementation.ipynb
04_advanced_patterns.ipynb
05_proof_of_concept.ipynb
```

---

## Research-to-Production Lifecycle

```plaintext
Learn
  → Experiment
    → Compare
      → Document
        → Implement
          → Test
            → Integrate
```

Research findings guide architectural decisions and the implementation of
reusable production-grade capabilities within Albus.

---

## Related Projects

- **Albus** — Framework for building intelligent applications.
