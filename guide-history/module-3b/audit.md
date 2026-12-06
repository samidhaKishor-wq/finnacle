# Module 3b: Audit Trail

## Start, 2026-12-06T12:37:49Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents work, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. In part 3a I added the MCP tool `get_my_expense_claims`; the MCP server also has `search_handbook` from Module 2.

In this part the desk gets an agent: a small loop in which the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Two guardrails matter, and both must be enforced in code, because a prompt can be talked out of a rule and code cannot:

- a question about another employee's claims is refused before any AI call, so nothing about it ever reaches the model;

- the agent stops after 4 AI calls for one message, so a confused model can't loop and spend money.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `mcp_runtime.py`: runs one message's work with a fresh MCP connection, in its own event loop. Call it as `handler.py` already does; don't open connections yourself.

- `model_tools.py`: `list_tools(session)` lists the MCP server's tools; `call_model(contents, tools)` makes one traced Gemini call that can request tools, and returns Gemini's own reply to keep in the conversation; `call_tool(session, name, arguments, asker_id)` calls an MCP tool with the asker in `_meta`; `tool_reply()` turns tool results into Gemini's next message; `ai_step()` and `tool_step()` make the "What I did" lines.

- `handler.py`: already calls `guard.refusal_for(text, asker_id)` first, then `agent.answer(session, text, asker_id)`. You fill those two functions.

- `tests/test_module3b.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill the two empty functions:

1. `guard.refusal_for(text, asker_id)`: if the message names a staff ID other than the asker's (for example E012 or e012), return a refusal with a title and a reason; otherwise return None.

2. `agent.answer(session, text, asker_id)`: a LangGraph `StateGraph` with a model step, a tool step, and an edge that sends the work back to the model after a tool call, or ends it after the answer or after 4 AI calls.

</task>

<rules>

- Change state only inside the steps (nodes). An edge only chooses where to go next: LangGraph ignores any state an edge changes, which leaves the reply empty.

- Return the answer with the steps in the order they happened: each AI call and each tool call.

- Use the versions pinned in `pyproject.toml`: `langgraph` 1.2.16. If you think a version is wrong, check PyPI rather than your memory.

- Keep it to these two functions. Conversation memory, questions back to the user and a YAML allow-list are in the full build that your facilitator shows; they are not part of this module.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.

2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.

3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.

4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the guard and the agent; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the existing code, guide history, and checklist. Created guide-docs structure for Module 3b.
**Decision:** Starting Module 3b following G.U.I.D.E. classroom workflow. Next: Requirements stage with verification questions.


## Requirements (questions), 2026-12-06T12:39:05Z
**Student said:** "write the questions"
**Done:** Created requirement-verification-questions.md with 6 questions about staff ID matching, state structure, and error handling.
**Decision:** Waiting for student's answers to the questions.


## Requirements, 2026-12-06T12:46:27Z
**Student said:** "answered all questions"
**Done:** Read the student's answers (all A except Q5: B for immediate stop on errors). Wrote requirements.md covering 11 functional requirements and 4 guardrails.
**Decision:** Waiting for student approval of requirements.md.


## Requirements approved, 2026-12-06T12:58:41Z
**Student said:** "approved"
**Done:** Requirements approved. Moving to Execution Plan stage.
**Decision:** Requirements finalized. Next: write execution-plan.md.


## Execution Plan, 2026-12-06T12:58:41Z
**Student said:** (continuing from approval)
**Done:** Wrote execution-plan.md detailing the two files to change, the order of work, and what we won't build.
**Decision:** Waiting for student approval of execution-plan.md.


## Execution Plan approved, 2026-12-06T13:02:45Z
**Student said:** "approved"
**Done:** Execution plan approved. Moving to Code Generation Plan stage (Build phase).
**Decision:** Execution plan finalized. Next: write code-generation-plan.md.


## Code Generation Plan, 2026-12-06T13:02:45Z
**Student said:** (continuing from approval)
**Done:** Wrote code-generation-plan.md with 9 steps: implement guard, set up agent imports, define state, write model/tool/routing functions, build graph, run tests.
**Decision:** Waiting for student approval of code-generation-plan.md.


## Code Generation Plan approved, 2026-12-06T13:04:07Z
**Student said:** "approved"
**Done:** Code generation plan approved. Starting code implementation.
**Decision:** Plan finalized. Next: write the code, ticking checkboxes as each step completes.


## Code and test run, 2026-12-06T13:08:41Z
**Student said:** (continuing from approval)
**Done:** Implemented guard.py and agent.py. Fixed naming conflict (tool_step helper vs node). All tests pass.
**Decision:** Code complete. Test results ready for student review.


## Code and test run approved, 2026-12-06T13:10:27Z
**Student said:** "continue"
**Done:** Student approved the code and test results. Moving to Finish stage.
**Decision:** Starting Finish stage: write Finish entry in audit.md, update guide-state.md, run key check, stage files.


## Finish, 2026-12-06T13:10:37Z

**What was built:**
Module 3b adds two guardrails to FinnacleDesk: a guard that refuses questions about other employees' data before any AI call, and an agent that runs the AI-tool loop with a 4-call limit.

**Files changed:**
- `guard.py`: Implemented `refusal_for()` with regex pattern `\b[Ee]\d{3}\b` to detect staff IDs, case-insensitive comparison to asker's ID
- `agent.py`: Implemented `answer()` as a LangGraph StateGraph with TypedDict state, model_step and tool_step nodes, and route_after_model conditional edge

**How it works:**
1. The guard scans the message text for staff IDs (E012 or e012 format)
2. If any ID doesn't match the asker's (case-insensitive), return refusal dict before the agent runs
3. The agent builds a graph: model step calls Gemini, tool step calls MCP tools, routing edge checks the 4-call limit and tool requests
4. State changes only happen inside the nodes (steps), never in the routing edge, as LangGraph requires
5. Tool errors stop the agent immediately (Q5 answer: B)

**Tests:**
- All 12 locked tests pass: `12 passed in 23.08s`
- Manual checks confirm: FIN-001 citation, EXP-0033 for E017, guard refusal with no AI/tool steps
- `uv run check.py`: 8/8 checks passed

**What was not built:**
Conversation memory, questions back to the user, and allow-lists are in the full build only, not this module.

**Suggestion for future:**
Add a configuration file for MAX_AI_CALLS so different environments (dev, prod) can have different limits without code changes.


## Commit, 2026-12-06T13:38:51Z
**Student said:** "start the server at 127.0.0.1 and commit with tag git tag -a module-3b -m "Module 3b: the guard and the agent""
**Done:** Started uvicorn server on http://127.0.0.1:8000. Committed 8 files (721 insertions). Created annotated tag module-3b. Working tree is clean.
**Decision:** Module 3b complete.
