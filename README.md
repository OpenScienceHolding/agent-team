# Agent Team System

Comprehensive quality assurance system with 3 agents for code review, spec validation, and development monitoring.

## Agents

1. **Code Review Agent** - Automated code quality checks
2. **Spec Guardian Agent** - Ensures SDD (Spec-Driven Development) compliance
3. **Meta-Monitor Agent** - Daily digest of development metrics

## Getting Started

```bash
pip install -r requirements.txt
python -m pytest agents/*/test_*.py -v
```

## Documentation

See `specs/` reference at https://github.com/OpenScienceHolding/specs-pipeline for detailed specification.

## Architecture

```
Git Event (Push/PR)
    ↓
Webhook Trigger
    ↓
[Code Review Agent] (async)
    ↓
[IF ✅] → [Spec Guardian Agent] (async)
    ↓
[Meta-Monitor Agent] (scheduled daily @ 8:00 AM)
```
