<!--
  Why qa is skill-shaped: it follows a repeatable multi-step procedure (determine focus →
  read relevant docs → dive into code → generate structured questions → write output file)
  and produces a concrete, reusable artifact. A helper that just injects a single prompt
  and returns a chat response with no file output or structured steps would be better left
  as a command.
-->

---
name: qa
description: Generate workshop questions about a specific aspect of the Gan Shmuel codebase. Reads relevant docs and code, then writes 5-7 structured questions to a questions-<focus>.md file.
allowed-tools: Read, Grep, Glob, Write
---

# QA Workshop Questions Skill

Generate 5-7 targeted workshop questions for a given focus area of the Gan Shmuel codebase. Output is written to a `questions-<slug>.md` file, not returned as a chat message.

---

## Step 1 — Determine focus area

Check the skill arguments. If a focus area is named (e.g., "billing rate logic", "devops", "frontend"), map it to the closest slug below. If no area is provided, list the options and ask once:

| # | Focus Area | Slug |
|---|-----------|------|
| 1 | Business Logic (weight formula, sessions, billing rates) | `business-logic` |
| 2 | Backend Architecture (FastAPI, repository pattern, async) | `backend-architecture` |
| 3 | Frontend Architecture (React + TypeScript, TanStack Query, MUI) | `frontend-architecture` |
| 4 | Database Design (MySQL schemas, Redis caching) | `database-design` |
| 5 | DevOps & Deployment (Docker Compose, Prometheus, Grafana) | `devops` |
| 6 | Integration Patterns (service communication, retry logic) | `integration-patterns` |
| 7 | All Areas (comprehensive) | `all-areas` |

---

## Step 2 — Read the relevant docs

Always read `CLAUDE.md` (repo root). Then read per focus:

| Focus | Additional files to read |
|-------|--------------------------|
| Business Logic | `weight-service/CLAUDE.md`, `billing-service/CLAUDE.md` |
| Backend Architecture | all three service CLAUDE.md files |
| Frontend Architecture | `frontend/CLAUDE.md` |
| Database Design | `billing-service/CLAUDE.md`, `weight-service/CLAUDE.md`, `shift-service/CLAUDE.md` |
| DevOps | `docker-compose.yml` |
| Integration Patterns | `billing-service/CLAUDE.md`, `weight-service/CLAUDE.md` |
| All Areas | all of the above |

---

## Step 3 — Dive into code (only what docs don't answer)

Read code files only when the docs leave a question open. Key targets per focus:

| Focus | Files to read |
|-------|--------------|
| Business Logic | `weight-service/src/utils/calculations.py`, `billing-service/src/services/` |
| Backend Architecture | a representative `src/routers/` file and `src/models/repositories.py` from one service |
| Frontend Architecture | `frontend/src/hooks/`, `frontend/src/services/` |
| Database Design | `billing-service/billingdb.sql`, weight-service Alembic migration files |
| DevOps | `docker-compose.yml` (already read in Step 2), any `prometheus.yml` if present |
| Integration Patterns | billing-service retry/backoff code in `src/services/` |
| All Areas | representative files from each row above |

---

## Step 4 — Generate 5-7 questions

Each question must follow this structure exactly:

```
### Q{n}: {question text — specific enough that the answer requires looking at real code}

**Look at:** `relative/path/to/file:line-range` or `GET /endpoint`
**Hands-on:** One concrete action the participant should take (run a curl, read a function, trace a code path, modify a value and observe the result)
```

Questions should:
- Require the participant to open and read actual code, not just recite docs
- Cover different sub-topics within the chosen focus area
- Escalate in difficulty (start with "what does X do", end with "why does X fail / how would you fix it")

---

## Step 5 — Write output file

Write the questions to `questions-{slug}.md` in the current working directory. Use this header:

```markdown
# Workshop Questions — {Full Focus Area Name}
Generated: {YYYY-MM-DD}

---
```

Then append the numbered questions from Step 4. Do not return the questions as a chat response — the file is the deliverable.

Confirm the file path to the user after writing.
