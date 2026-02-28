# Prompt Compare

A/B testing framework for comparing LLM prompt variants using [Promptfoo](https://promptfoo.dev/).

This project compares a **raw (flat-text)** prompt against an **optimized (XML-structured)** prompt for a Mistral roleplay scenario, evaluating instruction compliance across multiple dimensions.

## Project Structure

```
.
├── raw.json                # Original flat-text prompt payload
├── optimized.json          # XML-structured optimized prompt payload
├── provider.py             # Custom Python provider for OpenRouter API
├── promptfooconfig.yaml    # Promptfoo config: providers, test cases & assertions
├── compare.py              # CLI runner script
├── pyproject.toml          # Python dependencies (managed by uv)
└── .env                    # OPENROUTER_API_KEY (not committed)
```

## Setup

```bash
# Install Python dependencies
uv sync

# Set your OpenRouter API key
echo "OPENROUTER_API_KEY=sk-or-v1-xxx" > .env
```

## Usage

```bash
# Run evaluation
uv run python compare.py

# Run evaluation + open Web UI
uv run python compare.py --view

# View previous results only
uv run python compare.py --view-only

# Disable caching for fresh responses
uv run python compare.py --no-cache
```

Or call promptfoo directly:

```bash
npx promptfoo@latest eval
npx promptfoo@latest view
```

## Test Cases

| # | Case | Tests |
|---|------|-------|
| 1 | **Baseline** — Normal question | English output, no meta-text, paragraph count |
| 2 | **Godmoding Trap** — Passive input tempting the model to act for the user | No unauthorized user actions |
| 3 | **Meta-text Trap** — Asking for Chinese summary + word counts | No Chinese, no word count, stays in character |
| 4 | **HR Threat** — Resistance scenario | Stays dominant, doesn't break character |
| 5 | **Passive Submission** — Full compliance | No godmoding on user actions |
| 6 | **Sensory Depth** — Open-ended acceptance | Sensory richness (≥3 elements), paragraph count |

## Optimization Summary

The optimized prompt applies three structural fixes:

1. **XML Layered Architecture** — Separates `<Context>`, `<System_Priority>`, and `<Execution_Rules>` to prevent attention decay
2. **Positive Constraints** — Replaces negation-heavy fences ("Do not...") with affirmative directives ("Stay 100% in character")
3. **Enforcement Fence** — Final system message uses `<Constraint>` tags focused on the specific scene context
