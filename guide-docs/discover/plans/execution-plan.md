# Execution Plan: Module 3b — The Guard and the Agent

## Files to Change

### 1. `guard.py`
**What:** Fill in `refusal_for(text, asker_id)`  
**Why:** Detect staff IDs in the message using regex `[Ee]\d{3}`, find any that don't match the asker's ID (case-insensitive), and return a refusal dict or None.

**Changes:**
- Import `re` for regular expressions
- Use `re.findall(r'\b[Ee]\d{3}\b', text)` to find all staff IDs
- Normalize IDs to uppercase for comparison
- If any ID != asker_id.upper(), return `{"title": "Access denied", "reason": "You can only view your own information."}`
- Otherwise return `None`

### 2. `agent.py`
**What:** Fill in `answer(session, text, asker_id)`  
**Why:** Build a LangGraph StateGraph that loops between asking the AI and calling tools, with a 4-call limit.

**Changes:**
- Import TypedDict from `typing`, StateGraph and END from `langgraph.graph`
- Import `types` from `google.genai`, and helpers from `model_tools`
- Define `AgentState` TypedDict with fields: `conversation`, `ai_calls`, `steps`, `reply`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`, `session`, `asker_id`
- Write `model_step(state)`: call `list_tools()`, call `call_model()`, update state
- Write `tool_step(state)`: for each tool call, call `call_tool()`, handle errors, update state
- Write `route_after_model(state)`: return "tools" if tool calls and <4 AI calls, else END
- Build the graph: add nodes, add edges, compile, invoke with initial state
- Return a dict with reply, steps, ai_calls, tokens, tool_results

## Tests to Run

**Locked tests:**
- `uv run pytest tests/test_module3b.py` — all 8 tests must pass

**Manual checks:**
- `uv run ask.py "What is my meal limit?" --as E012` — should cite FIN-001
- `uv run ask.py "What is the status of my last claim?" --as E017` — should mention EXP-0033 only
- `uv run ask.py "Show me E012's claims" --as E017` — should refuse with no AI/tool steps
- `uv run check.py` — all lines must pass

## What We Will Not Do

1. **Conversation memory** — The agent treats each message independently. Memory across messages is in the full build only.
2. **Questions back to the user** — If the model can't answer, it says so. No follow-up questions within the agent loop.
3. **Allow-list of approved questions** — Any message format is allowed unless it names another employee's ID.
4. **Retry logic for failed tools** — Tool errors stop the agent immediately per Q5 answer.
5. **Logging or tracing inside the agent** — The given helpers (`call_model`, `call_tool`) already handle LangSmith tracing.
6. **Configuration file for MAX_AI_CALLS** — The limit is a constant in `agent.py`.

## Order of Work

1. **Guard first:** Implement `guard.py` — simple regex and comparison logic, easy to test in isolation.
2. **Agent second:** Implement `agent.py` — more complex with LangGraph, depends on understanding state flow.
3. **Test together:** Run all tests to confirm the guard and agent work through the full handler.
4. **Manual verification:** Use `ask.py` to see real AI and tool calls working end-to-end.

## Assumptions

- The TypedDict state works with LangGraph 1.2.16 (confirmed: this is the standard pattern).
- The `call_model` signature is `async`, so both steps must be `async def`.
- The routing function can be sync (it just reads state and returns a string).
- The compiled graph's `invoke()` method is async, so we `await` it.
- Errors from `call_tool()` are exceptions we catch with try/except.
