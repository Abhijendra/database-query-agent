# CLAUDE.md

Guidance for working on the **MS Teams DB Agent** — an AI agent that answers
natural-language questions about UPI transactions.

## Project overview

- A user asks a question.
- The agent classifies intent and **only** answers questions about the UPI
  transactions database.
- For DB questions it generates SQL, validates it, runs it against SQLite,
  summarizes the result in plain English, and posts the answer back to Teams.
- Off-topic questions are politely declined — the agent never answers general
  knowledge, math, coding, recipes, etc.

**Difficulty: Easy.** Keep the implementation simple and readable. Do not
over-engineer.

## Tech stack

- **Language:** Python
- **Agent orchestration:** LangGraph (model the pipeline as a graph of nodes)
- **Database:** SQLite
- **API layer:** FastAPI
- **LLM:** Provider-agnostic — must be swappable via config with no changes to
  agent logic.

## LLM configuration

- Wrap all model calls behind a single interface (e.g. `llm/client.py`).
- Select provider + model from env vars (e.g. `LLM_PROVIDER`, `LLM_MODEL`,
  `LLM_API_KEY`).
- Never hardcode a provider inside agent nodes. Switching providers must be a
  config change only.

## Agent pipeline (LangGraph)

Model these as graph nodes, top to bottom:

1. **Intent classification** — route the question to `db_query` or `off_topic`.
2. **Off-topic → Decline** — return a short refusal, skip the rest of the pipeline.
3. **Tables selection** — pick relevant table(s). Only `Transactions` exists today.
4. **SQL builder** — generate a SQLite query from the question + schema.
5. **Validation** — validate the SQL before running. On failure, loop back to the
   SQL builder. **Cap retries at `max_retries = 10`**, then return the DB-error
   message.
6. **Hit the DB** — execute against SQLite.
7. **Results** — branch on outcome: success / empty / error.
8. **Summarize** — convert rows into a natural-language answer.
9. **Post to Teams** — send the answer to the originating chat / meeting.

### Conversation memory

- Retain history **across questions** so the agent remembers prior context.
- Use **summarization** to keep memory compact — summarize older turns instead of
  storing every raw message.
- Write the outcome of every turn (including declines and error replies) back into
  memory, so follow-ups like "why?" have context.

### Fixed response strings

Use these exact messages:

- **Empty result:** `No rows found related to your question.`
- **DB error / retries exhausted:** `results not fetched from DB, please refine your question.`
- **Off-topic:** a brief, polite decline stating the agent only answers UPI
  transaction questions.

## Database schema

Single table: **`Transactions`** (SQLite).

Required columns: `payer_vpa` (TEXT), `payee_vpa` (TEXT), `timestamp` (DATETIME),
`status` (TEXT: `SUCCESS` / `FAILURE` / `PENDING`).

Other key columns: `txn_id` (PK), `rrn`, `amount`, `response_code`,
`failure_reason`, `txn_type`, `app_name`, `created_at`, `updated_at`, plus party,
bank, and device fields.

**Redundant columns exist by design.** When building SQL, **prefer the canonical
column** and ignore its redundant mirror:

- status → use `status`, not `is_successful`
- money → use `amount`, not `amount_paise`
- time → use `timestamp`, not `txn_date` / `txn_time`
- VPAs → use `payer_vpa` / `payee_vpa`, not `payer_handle` / `payee_handle`

SQLite notes:

- No native `ENUM`/`DECIMAL` — store `status` as TEXT with a `CHECK` constraint and
  money as REAL (or INTEGER paise).
- **Response time** is not a stored column yet. To support "average response time"
  questions, either add a `response_time_ms` column or derive it from
  `updated_at - created_at`. Pick one and keep it consistent.

## Sample valid questions (DB queries)

Classify these as `db_query` and answer them:

1. Give me the count of failure transactions in the last 1 hour.
2. Give me the count of success transactions in the last 15 minutes.
3. What was the time when the last successful transaction happened?
4. Give a summary of the last 50 transactions.
5. What is the average response time of transactions in the last 30 minutes?

Common patterns: counts by `status`, time-window filters on `timestamp`,
"last N" ordering, latest-event lookups, simple aggregates (count/avg/min/max).

## Sample off-topic questions (must decline)

Classify these as `off_topic` and refuse them:

1. What is UPI?
2. What is the distance between India and the US?
3. What is the radius of the Earth?
4. Solve a DSA question.
5. Who is the president of the US?
6. Give me a recipe for overnight oats.
7. Give me an architecture diagram of UPI.

Rule of thumb: if a question cannot be answered by querying the `Transactions`
table, it is off-topic — **even if it mentions UPI**.

## Conventions

- Keep nodes small and single-purpose; pass state through the LangGraph state object.
- All SQL is **read-only** (`SELECT`). Never generate `INSERT` / `UPDATE` /
  `DELETE` / `DROP`. Reject any non-SELECT query during validation.
- During validation, confirm the SQL is syntactically valid and references only
  existing columns before executing.
- Compute "last X minutes/hours" relative to the current time; parameterize windows.
- Log each step (intent, generated SQL, retry count, outcome) for debugging.
- Keep summaries short and factual; never invent numbers not present in the result set.

## Suggested structure

```
app/
  main.py          # FastAPI app
  graph.py         # LangGraph pipeline definition
  nodes/           # one file per node (classify, select_tables, build_sql, validate, run, summarize)
  llm/client.py    # provider-agnostic LLM interface
  memory.py        # summarization-based conversation memory
  db.py            # SQLite connection + read-only execution
  schema.sql       # Transactions DDL
```

## Out of scope (for now)

- Multiple tables or JOINs (only `Transactions` exists).
- Write operations of any kind.
- Answering anything outside the transactions database.