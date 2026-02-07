# 🏋️ Agent Bench

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
[![Tasks](https://img.shields.io/badge/tasks-7-blue.svg)](tasks/)

**A community-driven collection of real-world tasks for benchmarking AI agents.**

Not just LLMs. Not just chat. **Tool-using, environment-interacting, multi-step agents** that actually *do things*.

---

## Why Agent Bench?

LLM benchmarks test knowledge and reasoning in isolation. But modern AI agents operate in the real world — they write code, browse the web, manipulate files, debug systems, and chain together dozens of steps to accomplish goals.

**There's no standard way to measure how well they do this.**

Agent Bench fills that gap with:

- 🎯 **Real-world tasks** — not trivia, not toy problems. Tasks that mirror what agents actually need to do.
- 📏 **Objective validation** — every task has concrete success criteria (file exists? content matches? tests pass?).
- ⏱️ **Time-bounded execution** — because an agent that takes 30 minutes to rename a file isn't useful.
- 🏷️ **Categorized difficulty** — from simple file operations to complex multi-step projects.
- 🔌 **Agent-agnostic** — works with any agent framework. Your agent just needs to attempt the task.

## Task Categories

| Category | What it tests | Example |
|----------|--------------|---------|
| **File Ops** | File manipulation, parsing, transformation | CSV column extraction and filtering |
| **Web Research** | Information gathering, synthesis | Competitive landscape analysis |
| **Debugging** | Code comprehension, bug identification | Fix a broken Python module |
| **Data Analysis** | Statistical reasoning, visualization | Sales trend identification |
| **Multi-Step** | Planning, sequencing, tool coordination | Full project scaffolding |
| **Coding** | Software engineering, architecture | Build a REST API from spec |
| **Reasoning** | Logical deduction, conflict resolution | Dependency version conflicts |

## Quick Start

### Run a single task

```bash
pip install -r runner/requirements.txt
python runner/run.py tasks/file-ops/csv-transform.yaml
```

### Run all tasks

```bash
python runner/run.py tasks/
```

### Run a category

```bash
python runner/run.py tasks/debugging/
```

## How It Works

1. **Task Definition** — Each task is a YAML file describing what the agent should do, what setup is needed, and how to validate success.
2. **Agent Execution** — The runner prints the task prompt. Your agent (or a human!) attempts it. The runner measures time.
3. **Validation** — The runner checks success criteria: files exist, content matches patterns, commands succeed, etc.
4. **Scoring** — Pass/fail per task, with timing. Results are saved to `results/`.

## Task Format

Every task YAML follows a [schema](tasks/schema.json):

```yaml
id: csv-transform
name: CSV Column Transform
description: Extract and filter specific columns from a CSV file
category: file-ops
difficulty: easy
time_limit_seconds: 120
tags: [csv, parsing, data, file-manipulation]

setup:
  files:
    - path: input.csv
      content: |
        name,age,city,salary
        Alice,30,NYC,95000
        Bob,25,LA,72000
        ...

prompt: |
  Transform input.csv: extract only the name and salary columns,
  filter rows where salary > 80000, and save to output.csv.

validation:
  - type: file_exists
    path: output.csv
  - type: content_matches
    path: output.csv
    pattern: "Alice,95000"
```

## Contributing

We need more tasks! See [CONTRIBUTING.md](CONTRIBUTING.md) for how to add your own.

The goal is to build a comprehensive, community-maintained benchmark that keeps pace with agent capabilities. Every real-world task you've seen an agent struggle with (or nail) is a candidate.

## Philosophy

- **Practical over academic** — tasks should reflect real usage, not contrived puzzles
- **Deterministic validation** — every task must have objectively checkable success criteria
- **Progressive difficulty** — easy tasks build confidence; hard tasks reveal limits
- **Agent-agnostic** — no framework lock-in, no special APIs required
- **Community-driven** — the best benchmarks come from real-world experience

## Roadmap

- [ ] Leaderboard website
- [ ] CI integration for automated runs
- [ ] Agent adapter framework (OpenAI, Anthropic, LangChain, etc.)
- [ ] Task versioning and difficulty calibration
- [ ] Composite scoring system

## License

MIT — see [LICENSE](LICENSE).

---

*Built by the community, for the community. Star ⭐ the repo if you find it useful.*
