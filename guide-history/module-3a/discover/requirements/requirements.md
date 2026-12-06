# Requirements: Module 3a — Expense Claims Tool

## Goal

Build `get_my_expense_claims`, an MCP tool that returns an employee's own expense claims as JSON. The tool enforces data privacy: an employee sees only their own claims, never another employee's data, regardless of how the AI model phrases the request.

## Functional Requirements

**FR1: Identity from system, not from model**  
The tool reads who is asking from `ctx.request_context.meta.asker_id`, set by the desk's runtime. The tool accepts zero input parameters, so the AI model has no way to specify an employee ID in the tool's arguments.  
**Test:** The tool's input schema has no properties. A Pydantic model with no fields validates the empty input.

**FR2: Return only the asker's claims**  
The tool filters `data/expense_claims.csv` to rows where `employee_id` matches the `asker_id` from meta, and returns them as a JSON list of objects, newest expense first (sorted by `expense_date` descending).  
**Test:** Calling with asker E017 returns only EXP-0033. Calling with E012 returns EXP-0031 and EXP-0027 in that order.

**FR3: Complete claim data**  
Each claim object includes all eight CSV fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates stay as YYYY-MM-DD strings, amounts become integers.  
**Test:** The claim object for EXP-0033 has all eight fields. `expense_date` is "2026-12-07". `amount` is the integer 4200.

**FR4: Empty result for unknown employee**  
If the `asker_id` doesn't match any employee in the CSV, the tool returns an empty JSON list `[]`.  
**Test:** Calling with asker E999 returns `[]`.

**FR5: Clear description for the AI model**  
The tool's docstring states what it returns (a JSON list of the asker's expense claims), lists each field with its format (dates as YYYY-MM-DD, amounts in rupees), and says it takes no input.  
**Test:** The docstring is read by the MCP client and shown to the AI model when it lists available tools.

## Guardrails

**G1: No asker means no data**  
If `ctx.request_context.meta` has no `asker_id` attribute, the tool raises an error that includes the word "asker". The tool never returns claims when it doesn't know who is asking.  
**How enforced:** The tool checks `getattr(ctx.request_context.meta, "asker_id", None)`. If the result is `None`, the tool raises `ValueError("No asker provided")` before reading the CSV.  
**Test:** A call with no meta returns `isError=True` and a message containing "asker".

**G2: No data leakage through logging**  
The MCP server uses standard output to communicate with the desk. The tool logs to standard error only (`logger.info` from Python's logging module, configured to stderr). No print statements.  
**How enforced:** Use `logger.info()` for any diagnostic output. Never call `print()`.  
**Test:** Run the tool and check that standard output contains only MCP protocol JSON, not log messages.

**G3: Model cannot override identity**  
The tool's input schema has zero parameters. Even if the AI model tries to pass an `employee_id` argument, the MCP framework rejects the call before the tool function runs.  
**How enforced:** The tool function signature has only one parameter: `ctx: Context`. A Pydantic model with no fields validates that the input is an empty object `{}`.  
**Test:** The input schema's `properties` is an empty dict or absent.

## How Requirements Will Be Tested

| Requirement | Test Method | Expected Result |
|---|---|---|
| FR1 | `test_the_tool_takes_no_inputs` | Input schema has no properties |
| FR2 | `test_an_employee_sees_only_their_own_claims` | E017 gets only EXP-0033 |
| FR2 | `test_claims_come_newest_first` | E012 gets EXP-0031, then EXP-0027 |
| FR3 | `test_each_claim_has_the_described_fields` | All eight fields present, correct types |
| FR4 | `test_an_unknown_employee_gets_no_claims` | E999 gets `[]` |
| FR5 | Manual: `uv run mcp list` | Docstring is clear and complete |
| G1 | `test_a_call_with_no_asker_is_refused` | Error with "asker" in message |
| G2 | Manual: run tool, check stdout | Only MCP JSON on stdout |
| G3 | `test_the_tool_takes_no_inputs` | No way to pass employee_id |

The locked test file `tests/test_module3a.py` validates FR1–FR4 and G1, G3. G2 and FR5 are checked manually during code review. The command `uv run tools_check.py --as E017` confirms the tool works through the full runtime stack.
