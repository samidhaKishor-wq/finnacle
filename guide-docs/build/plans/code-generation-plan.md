# Code Generation Plan: Module 3a

This plan builds `get_my_expense_claims` in `finnacle_mcp_server/server.py`. Each step gets checked off when complete.

## Steps

### Step 1: Create the empty input model
- [x] Add a Pydantic `BaseModel` class named `GetMyExpenseClaimsInput` with no fields
- [x] This enforces that the tool accepts no parameters, so the AI model has no way to specify an employee

**Why this matters:** Security. If the model could pass an `employee_id` parameter, it might try to fetch another employee's claims.

---

### Step 2: Write the tool function signature
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str`
- [x] Add a docstring that describes what the tool returns, lists all eight fields with formats, and states it takes no input

**Pattern:** Follow `search_handbook` — the docstring is what the AI model sees when it lists available tools.

---

### Step 3: Read and validate the asker_id from meta
- [x] Use `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] If `asker_id` is `None`, raise `ValueError("No asker provided in request meta")`
- [x] Log with `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why getattr:** The meta is an object, not a dict. `getattr()` safely returns `None` if the attribute is missing.

---

### Step 4: Set up CSV reading
- [x] Import `csv` and `Path` (already imported in the file)
- [x] Define `claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open the file with `open(claims_file, encoding="utf-8")` and create a `csv.DictReader`

**Why Path:** The server runs as a separate process, so relative paths are relative to the server file, not the project root.

---

### Step 5: Filter claims by employee_id
- [x] Read all rows from the CSV reader
- [x] Filter to rows where `row["employee_id"] == asker_id`
- [x] Store the filtered claims in a list

**Data structure:** Each row is a dict with keys matching the CSV header.

---

### Step 6: Sort claims by expense_date descending
- [x] Sort the filtered claims list by `expense_date`, newest first
- [x] Use `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`

**Why expense_date:** The requirement says "newest first". The test expects E012's claims as EXP-0031 (2026-12-02) then EXP-0027 (2026-11-20).

---

### Step 7: Convert amount to integer
- [x] For each claim, convert the `amount` field from string to int
- [x] `claim["amount"] = int(row["amount"])`

**Why int:** The CSV has whole numbers like "650". The test checks types, and amounts are conceptually integers (rupees, no decimals).

---

### Step 8: Handle decided_by empty value
- [x] The CSV has an empty string for `decided_by` on pending claims
- [x] Keep it as an empty string in the JSON (don't convert to null)

**Why:** The test expects all eight fields. An empty string is valid — it means no one has decided yet.

---

### Step 9: Return as JSON
- [x] Use `json.dumps(claims, ensure_ascii=False)` to convert the list to a JSON string
- [x] Return the JSON string

**Why ensure_ascii=False:** Names and vendors might have non-ASCII characters. Keep them readable.

---

### Step 10: Run all tests and verify
- [x] `uv run pytest tests/test_module3a.py` — all tests pass
- [x] `uv run tools_check.py --as E017` — returns only EXP-0033
- [x] `uv run tools_check.py --as E012` — returns EXP-0031 and EXP-0027 in that order
- [x] `uv run check.py` — all checks pass

**Success criteria:** All four commands pass with no errors.

---

## Implementation Notes

**Logging:** Use `logger.info()` for diagnostics, never `print()`. The MCP server uses stdout for protocol messages.

**Error handling:** Only one error case matters: missing asker_id. Raise a clear ValueError. If the CSV is missing, let Python's default FileNotFoundError bubble up — that's a configuration error.

**CSV format:** The file has a header row. `DictReader` handles it automatically. All values come as strings, so convert amount to int.

**Testing strategy:** The locked test file drives development. Each test checks one requirement. Run the tests after each step to catch issues early.
