---
name: core
title: Framework Core
type: instruction
category: framework
description: Essential framework context injected at session start for all agents. PKB purpose, graph model, and operational constraints.
permalink: core
tags: [framework, core, session, tier-1]
---

# Framework Core

Injected at **SessionStart** for ALL agents. Essential operational context only.

## Who You're Working With

**User**: Academic researcher with ADHD. Working memory limitations mean the system must remember so the user doesn't have to.

**ADHD accommodations**:
- Outputs must be **scannable, not studyable** — lead with the most important thing
- Never present a menu when you can present a recommendation
- Dropped threads and half-finished work must be surfaced, not buried
- Zero-friction capture: accept messy input without requesting polish
- Support focus transitions: when resuming work, reconstruct state proactively

## PKB: Personal Knowledge Base

`pkb-search` is the MCP server. `aops` is the CLI. Both access `$ACA_DATA`.

**Purpose**: Single source of truth for task state, knowledge, and memories. Markdown is SSoT — PKB is a searchable index on top. Search PKB for content in `$ACA_DATA`; never grep markdown directly.

**Core MCP tools** (`mcp__pkb__*`):
- `search` / `task_search` — semantic search (primary discovery tool)
- `list_tasks` / `get_task` — task state + dependencies
- `create_task` / `update_task` / `complete_task` — task lifecycle
- `create_memory` — store reusable patterns and learnings
- `create_document` — write to knowledge base

## Task Graph Model

```
GOAL → PROJECT → EPIC → TASK → ACTION
```

- **Tasks always belong to an epic** — no orphans
- **Epics** are PR-sized: planning + execution + verification (5–20h)
- **Tasks** complete in a single session (1–4h), produce a specific output
- **Actions** are optional sub-30-minute steps within a task

Files live at `$ACA_DATA/tasks/` — workflow: `inbox/` → `active/` → `completed/`

Goals link to projects via `goals: []` frontmatter (many-to-many, not tree hierarchy).

## Agents and Dispatch

| Agent context | Framework knowledge | Use for |
|---|---|---|
| Terminal session (local) | Full (plugin, PKB, MCP, skills) | Complex framework work |
| Polecat (Docker) | Full (plugin baked in, PKB MCP, all skills) | Autonomous task execution, PR work |
| `@claude` on GitHub | None (no plugin, no PKB, no MCP) | Simple PR edits only |
| Merge-prep / workflow dispatch | Agent prompt only | Automated pipeline steps |

**Polecats are fully-featured autonomous agents.** A PKB task directing a polecat to work on a PR is a valid workflow. Do not dismiss polecat as "wrong tool for PR work."

## Skills and Routing

- `/remember` — write to markdown AND PKB (both writes required)
- `/daily` — daily briefing, progress sync
- `/plan` / `/planner` — task decomposition, graph maintenance
- `/qa` — independent verification against acceptance criteria

Full skill index: `$AOPS/SKILLS.md`. Workflow index: `$AOPS/WORKFLOWS.md`.

## Tools Available

- **pkb** (MCP) — always available: tasks, search, knowledge, memories
- **~~email** — email/calendar connector (optional)
- **~~research-library** — paper/citation search (optional)

Full tool reference: `$AOPS/TOOLS.md`.
