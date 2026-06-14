# Spec: Conversation Memory

## Overview
Implement summarization-based conversation memory so the agent retains context
across questions within a session. Without this, each question is answered in
isolation — a follow-up like "why did it fail?" has no context to draw from.
History flows through LangGraph state, is passed to LLM nodes so they can use
prior context, written back after every turn (including declines and errors),
and compressed via LLM summarization when it grows long to keep memory compact.

## Depends on
- Step 1: Intent classification (node exists)
- Step 2: SQL builder (node exists)
- Step 3: SQL validation (node exists)
- Step 4: Result summarizer (node exists)

All pipeline nodes must already be working before wiring in memory.

## Implementation steps

1. **Create `app/memory.py`**
   - Define a `MemoryManager` class (or simple functions) with two responsibilities:
     - `append_turn(history, question, answer)` — adds `{"role": "user", "content": question}` and `{"role": "assistant", "content": answer}` to the history list.
     - `maybe_summarize(history, llm, threshold=10)` — if `len(history) > threshold`, call the LLM to compress the oldest messages into a single summary message, then return `[summary_message] + recent_messages`.
   - The summarization prompt should instruct the LLM to produce a compact factual summary of the conversation so far (no invented details).

2. **Update `app/state.py`** *(already done)*
   - `conversation_history: List[dict]` is already added to `AgentState`.

3. **Pass history into LLM nodes**
   - In `nodes/intent_classifier.py`: prepend `conversation_history` to the messages list sent to the LLM, so prior context informs classification.
   - In `nodes/sql_builder.py`: include `conversation_history` so the SQL builder understands follow-up references (e.g., "same time window as before").
   - Other nodes (table_selector, result_summarizer) can optionally receive history but it is lower priority.

4. **Write outcome back to memory after each turn**
   - In `graph.py`, after the graph runs for a turn, call `append_turn` with the question and the final answer (summary, decline message, or error message).
   - Then call `maybe_summarize` and store the result back.
   - The final answer lives in `state["summary"]` for DB queries, or is set by the `decline` / `end_with_error` nodes — make sure all paths write a consistent `state["final_answer"]` field so memory always has something to store.

5. **Add `final_answer` to `AgentState`**
   - Add `final_answer: Optional[str]` to `state.py`.
   - Each terminal node (`decline`, `end_with_error`, `summarize_result`) sets `state["final_answer"]` to the message that will be returned to the user.

6. **Persist history across HTTP requests in `app/main.py`**
   - Add an in-memory store: `sessions: dict[str, list] = {}`.
   - The `/ask` endpoint should accept a `session_id` (or derive it from a Teams `thread_id`).
   - Before invoking the graph, load `sessions[session_id]` (defaulting to `[]`) and inject it as `conversation_history` in the initial state.
   - After the graph returns, save the updated `conversation_history` back to `sessions[session_id]`.

## Files to change

| File | What changes |
|---|---|
| `app/state.py` | Add `final_answer: Optional[str]` field (history already added) |
| `app/graph.py` | After graph run: call `append_turn` + `maybe_summarize`; pass history back |
| `app/main.py` | Add session store; load/save history around each graph invocation |
| `app/nodes/intent_classifier.py` | Pass `conversation_history` to LLM messages |
| `app/nodes/sql_builder.py` | Pass `conversation_history` to LLM messages |
| `app/nodes/decline.py` | Set `state["final_answer"]` |
| `app/nodes/db_status_provider.py` | Set `state["final_answer"]` |
| `app/nodes/result_summarizer.py` | Set `state["final_answer"]` (copy from `summary`) |

## Files to create

| File | Purpose |
|---|---|
| `app/memory.py` | `append_turn` and `maybe_summarize` functions |

## New dependencies

No new dependencies. Uses the existing LLM client (`app/llm/client.py`) for summarization.

## Definition of done

- [ ] Asking "Give me the count of failures in the last hour" followed by "what about successes?" returns the success count for the same time window — without repeating the time window in the second question.
- [ ] After an off-topic decline, asking "why can't you answer that?" returns a response that references the previous question.
- [ ] After a DB error, asking "why?" returns a response that references the failed query attempt.
- [ ] Sending 12 turns to the same session results in `conversation_history` being compressed (older turns replaced by a summary message) rather than growing to 24 messages.
- [ ] Two different `session_id` values maintain completely independent histories.
- [ ] Restarting the server clears all session history (in-memory store is reset — this is acceptable for now).
