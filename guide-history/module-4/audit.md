# Module 4 Audit Trail

## Start, 2026-12-06T15:55:00Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read guide state, test file, claim_decision.py, claim_rules.py, checklist, and rule_card.csv.

**Decision:** Starting Module 4 from the beginning. The task is to implement `decide_claim()` in `claim_rules.py` with three rules in plain Python: FIN-001 (meal limit by grade), FIN-003 (30-day deadline), and FIN-008 (duplicate detection).

## Requirements, 2026-12-06T16:01:07Z
**Student said:** "answered all questions"

**Done:** Wrote requirements.md with five functional requirements and three guardrails covering the three rules, decision logic, check records, pure function constraint, duplicate refusal, and cautious approval.

**Decision:** Requirements are ready for review.

## Execution Plan, 2026-12-06T16:09:01Z
**Student said:** "approved"

**Done:** Starting execution plan.

**Decision:** Requirements approved. Moving to execution plan.

## Code Generation Plan, 2026-12-06T16:11:56Z
**Student said:** "continue"

**Done:** Wrote execution-plan.md describing the single file change to claim_rules.py, tests to run, and what will not be done.

**Decision:** Execution plan implicitly approved. Moving to code generation plan.

## Code and Test Run, 2026-12-06T16:14:52Z
**Student said:** "approved"

**Done:** Wrote code generation plan with 10 steps covering helper function, duplicate set, date parsing, all three checks, decision logic, and edge case handling.

**Decision:** Code generation plan approved. Starting implementation.

## Finish, 2026-12-06T16:27:44Z
**Student said:** "continue"

**Done:** Implemented decide_claim() with all three rules (FIN-001, FIN-003, FIN-008), ran all tests successfully (11/11 Module 4 tests, 43/43 full suite), integration test approved claim with AUTO-001, and check.py passed all 8 checks.

**Decision:** Code and tests complete. Moving to Finish stage.
