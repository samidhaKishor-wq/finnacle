# Requirements: Module 3b — The Guard and the Agent

## Goal

Add two guardrails to FinnacleDesk's message handler: a guard that refuses questions about other employees' data before any AI call, and an agent that limits the AI to 4 calls per message. The guard enforces data privacy in code (not just in a prompt), and the agent prevents runaway costs from a confused model.

## Functional Requirements

**FR1: The guard detects staff IDs in the message**  
The guard uses a regular expression to find staff IDs in the format E### or e### (letter E, case-insensitive, followed by exactly three digits). It finds all matches in the message text.  
**Test:** `test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims" and "show me e012's claims" are caught.

**FR2: The guard refuses if another employee's ID appears**  
If any staff ID in the message is different from the asker's own ID (case-insensitive comparison), the guard returns `{"title": "...", "reason": "..."}` with a clear explanation. If the message names only the asker's ID, or no IDs at all, the guard returns `None` and the message continues to the agent.  
**Test:** `test_the_guard_refuses_another_employees_id` confirms E017 cannot ask about E012. `test_the_guard_lets_through_no_id_or_the_askers_own` confirms "What is my last claim?" and "Show me E017's claims" (from E017) pass through.

**FR3: A refused message never reaches the AI**  
When the guard returns a refusal, `handler.py` returns immediately with one refusal step. The agent is never called, so the AI model and tools never see the message.  
**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms the fake model's call count stays at zero, and the steps list contains only `["refusal"]`.

**FR4: The agent uses a LangGraph StateGraph**  
The agent builds a `StateGraph` with TypedDict state, two nodes (model step and tool step), and a conditional edge that routes back to the model after tools, or ends when the model gives an answer or the limit is hit.  
**Test:** Verified by all agent tests running successfully, confirming the graph structure works.

**FR5: The model step calls the AI and updates state**  
The model step calls `call_model()` with the conversation and tools, increments the AI call counter, appends the AI step to the steps list, accumulates tokens, and appends the model's reply to the conversation. If the model returns text (not just tool requests), that text becomes the reply.  
**Test:** `test_the_agent_calls_the_tool_then_answers` confirms the reply is "Your last claim, EXP-0033, is pending." and `ai_calls` is 2.

**FR6: The tool step calls each requested tool and updates state**  
The tool step calls `call_tool()` for each tool the model requested, collects the results, appends a tool step for each call, appends the tool results to `tool_results` list, and adds Gemini's tool reply message to the conversation.  
**Test:** `test_the_agent_calls_the_tool_then_answers` confirms `get_my_expense_claims` ran and returned EXP-0033.

**FR7: The routing edge decides where to go next**  
After the model step: if the model asked for tools and fewer than 4 AI calls have been made, go to the tool step; otherwise end. After the tool step: always go back to the model step.  
**Test:** `test_the_steps_are_in_the_order_they_happened` confirms the order is `["ai", "tool", "ai"]`, showing the routing worked.

**FR8: The agent stops after 4 AI calls**  
When the AI call counter reaches 4, the routing edge ends the graph, even if the model just asked for more tools. The reply may be empty if the model never gave text.  
**Test:** `test_the_agent_stops_after_four_ai_calls` confirms a model that asks for tools 100 times is stopped at 4 calls.

**FR9: Steps appear in chronological order**  
The steps list shows what happened in time order: AI call 1, any tool calls from that turn, AI call 2, any tool calls from that turn, etc.  
**Test:** `test_the_steps_are_in_the_order_they_happened` confirms `["ai", "tool", "ai"]`.

**FR10: Token counts are summed across all AI calls**  
The agent returns `input_tokens`, `output_tokens` and `total_tokens`, each summed from every AI call's `usage_metadata`.  
**Test:** `test_the_tokens_are_added_up` confirms two AI calls with 100/20/120 each sum to 200/40/240.

**FR11: Tool results are kept for citation logic**  
Each tool call adds `{"name": tool_name, "data": result}` to the `tool_results` list. The handler uses this to show handbook citations.  
**Test:** `test_the_agent_calls_the_tool_then_answers` confirms `tool_results` contains the claims data.

## Guardrails

**G1: Data privacy enforced before the AI sees the message**  
The guard runs before `agent.answer()` is called. A message about another employee's data is refused with no AI call and no tool call. The model cannot be talked out of this rule because it never sees the refused message.  
**How enforced:** `handler.py` calls `guard.refusal_for()` first. If it returns a dict, the handler calls `_refusal()` and returns immediately, never reaching `run_with_mcp()`.  
**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms zero AI calls and steps `["refusal"]`.

**G2: Cost control: hard limit on AI calls**  
The agent stops after 4 AI calls to one message, even if the model keeps asking for tools. This prevents a confused or malicious prompt from looping and running up API costs.  
**How enforced:** The state's `ai_calls` counter is incremented in the model step. The routing edge checks `if state["ai_calls"] >= MAX_AI_CALLS` before allowing another turn.  
**Test:** `test_the_agent_stops_after_four_ai_calls` confirms a model that never stops asking is capped at 4.

**G3: State changes only in nodes, not edges**  
LangGraph ignores state changes made in an edge function. All state updates (incrementing counters, appending to lists, setting reply) happen inside the model step or tool step, never in the routing edge.  
**How enforced:** The routing edge is a pure function that returns a string node name based on state, without modifying state.  
**Test:** If this rule is broken, the reply field stays empty and the first test fails with "The reply is missing."

**G4: Tool errors stop the agent**  
If `call_tool()` raises an exception, the tool step catches it and the agent stops immediately, returning whatever reply exists (may be empty).  
**How enforced:** The tool step wraps `call_tool()` calls in try/except. On exception, it breaks the loop and doesn't add more results.  
**Test:** Not covered by locked tests, but prevents the agent from passing bad data to the model.

## How Requirements Will Be Tested

| Requirement | Test Method | Expected Result |
|---|---|---|
| FR1, FR2 | `test_the_guard_refuses_another_employees_id` | "Show me E012's claims" from E017 is refused |
| FR2 | `test_the_guard_lets_through_no_id_or_the_askers_own` | "What is my last claim?" passes through |
| FR3, G1 | `test_a_refused_message_makes_no_ai_call_and_no_tool_call` | Zero AI calls, steps `["refusal"]` |
| FR5, FR6, FR11 | `test_the_agent_calls_the_tool_then_answers` | Reply is correct, tool ran, 2 AI calls |
| FR7, FR9 | `test_the_steps_are_in_the_order_they_happened` | Steps are `["ai", "tool", "ai"]` |
| FR10 | `test_the_tokens_are_added_up` | 200 input, 40 output, 240 total |
| FR8, G2 | `test_the_agent_stops_after_four_ai_calls` | Stops at 4 even when model loops |
| All | `test_two_messages_in_a_row_through_the_chat_page` | Two messages work, each with fresh MCP connection |
| Manual | `uv run ask.py "What is my meal limit?" --as E012` | Cites FIN-001 from handbook |
| Manual | `uv run ask.py "What is the status of my last claim?" --as E017` | Mentions EXP-0033 only |
| Manual | `uv run ask.py "Show me E012's claims" --as E017` | Refused, no AI or tool call |
| Manual | `uv run check.py` | All checks pass |

The locked test file `tests/test_module3b.py` validates FR1–FR11 and G1–G3. G4 is enforced but not tested. Manual checks confirm the full stack works through `ask.py` and that `check.py` finds no issues.
