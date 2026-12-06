# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool function after the `search_handbook` tool. This is the only application code change.

**What will be added:**
- An empty Pydantic model `GetMyExpenseClaimsInput` to enforce zero parameters
- A tool function `get_my_expense_claims(ctx: Context)` decorated with `@mcp.tool()`
- Logic to read `asker_id` from meta, validate it exists, read the CSV, filter by employee_id, sort by expense_date descending, convert amount to int, and return JSON

**Pattern to follow:** The existing `search_handbook` tool shows how to declare a tool, write its description, read the asker from meta, and log to stderr.

## Tests to Run

### During development:
1. `uv run pytest tests/test_module3a.py -v` — the locked tests that define success
2. `uv run tools_check.py --as E017` — verify E017 sees only EXP-0033
3. `uv run tools_check.py --as E012` — verify E012 sees only their two claims in correct order
4. `uv run check.py` — the project's style and correctness checks

### After code is complete:
5. Manual check: `uv run mcp list` to review the tool's description as the AI model would see it
6. Manual check: Run one tool call and confirm stdout contains only MCP JSON (no print statements)

## What Will Not Be Done

**Not building:**
- Changes to `mcp_runtime.py` — it already works and passes the asker_id correctly
- Changes to any test files — `tests/test_module3a.py` is locked
- Changes to `data/expense_claims.csv` or `data/employees.csv` — using as-is
- A database layer — reading CSV directly is sufficient for this module
- Pagination — returning all matching claims
- Caching — reading CSV fresh on each call
- Input validation beyond checking for the asker — the CSV is trusted data
- A tool to update or create claims — this is read-only
- Integration with the chat page — that's Module 3b

**Why:** This module has one deliverable: the tool itself. Module 3b will build the agent that decides when to call this tool. Keep the scope minimal and testable.

## Order of Work

1. Write the empty Pydantic input model
2. Write the tool function signature and docstring
3. Add logic to read and validate asker_id from meta
4. Add CSV reading and filtering logic
5. Add sorting by expense_date descending
6. Convert amount to int and format the result
7. Run all tests and fix any failures
8. Manual review of description and stdout
