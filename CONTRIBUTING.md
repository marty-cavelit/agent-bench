# Contributing to Agent Bench

Thanks for helping build the benchmark! Every task you add makes agent evaluation better for everyone.

## Adding a Task

### 1. Choose a category

Pick from existing categories or propose a new one:

- `file-ops` — File creation, transformation, parsing
- `web-research` — Information gathering and synthesis
- `debugging` — Finding and fixing bugs
- `data-analysis` — Working with data, statistics, visualization
- `multi-step` — Complex tasks requiring planning and sequencing
- `coding` — Writing code, building features
- `reasoning` — Logic, deduction, problem-solving

### 2. Create the YAML file

```
tasks/<category>/<task-name>.yaml
```

Follow the [schema](tasks/schema.json). Required fields:

| Field | Description |
|-------|-------------|
| `id` | Unique identifier (kebab-case) |
| `name` | Human-readable name |
| `description` | What the task tests |
| `category` | One of the categories above |
| `difficulty` | `easy`, `medium`, or `hard` |
| `time_limit_seconds` | Max time for completion |
| `tags` | Searchable labels |
| `setup` | Files or context the agent starts with |
| `prompt` | Exactly what to tell the agent |
| `validation` | How to verify success |

### 3. Validation types

- **`file_exists`** — Check that a file was created
- **`content_matches`** — Check file content against a regex pattern
- **`content_equals`** — Check exact file content
- **`command_succeeds`** — Run a command and check exit code 0
- **`command_output_matches`** — Run a command and match output against a pattern
- **`json_field_equals`** — Check a specific field in a JSON file

### 4. Test it yourself

```bash
python runner/run.py tasks/<category>/<your-task>.yaml --dry-run
```

Make sure validation is deterministic — it should pass every time when done correctly, and fail when not.

### 5. Submit a PR

- One task per PR (unless they're related)
- Include a brief description of what the task tests and why it's useful
- Ensure your YAML validates against `tasks/schema.json`

## Guidelines

- **Be specific** — Vague prompts lead to ambiguous validation
- **Be realistic** — Tasks should reflect things agents actually need to do
- **Be fair** — Don't require domain-specific knowledge that only a human would have
- **Be deterministic** — Validation should have one clear answer
- **Set reasonable time limits** — A human expert should be able to complete it in roughly the time limit

## Questions?

Open an issue. We're friendly.
