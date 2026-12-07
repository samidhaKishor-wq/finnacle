# Module 4 Execution Plan

## File Changes

### 1. `claim_rules.py` (modify)
Replace the `NotImplementedError` stub in `decide_claim()` with the implementation of three rules:
- FIN-001: Check amount against meal limit for the employee's grade
- FIN-003: Check expense age against 30-day deadline
- FIN-008: Check for duplicate (same vendor and date in earlier claims)

This is the only file that changes in this module.

## Tests to Write

No new test files. The locked test file `tests/test_module4.py` already has 11 tests covering:
- All three rules with passing and failing cases
- Edge cases: exact limits, over-by-one, missing grade
- Duplicate priority over deadline
- Check record format

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module4.py` — must pass all 11 tests
2. **Full suite:** `uv run pytest` — must pass all tests including earlier modules
3. **Integration test:** 
   - `uv run ask.py --receipt receipts/RC-14.png --as E012` (read receipt)
   - `uv run ask.py "Yes, file it" --as E012` (file claim)
   - Expected: "Approved automatically (AUTO-001)"
4. **Code quality:** `uv run check.py` — must pass all checks

## What We Will Not Do

- Change any other files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, or the test file)
- Add AI calls, file I/O, database queries, or system clock access to `decide_claim()`
- Add new features beyond the three rules (suggestions for improvements come at Finish)

## Implementation Strategy

The function will follow this sequence:

1. **Build duplicate detection set:** Create a set of (normalized_vendor, date) pairs from `earlier_claims` once at the start. Vendor normalization: strip whitespace, collapse multiple spaces to one, convert to lowercase.

2. **Parse expense date:** Convert `expense_date` string to `datetime.date` using `date.fromisoformat()`. Handle malformed dates defensively by sending to manager review.

3. **Run all three checks in order:**
   - FIN-001: Look up grade in `rules["meal_limit"]`, compare amount
   - FIN-003: Calculate age in days, compare to `rules["max_age_days"]`
   - FIN-008: Normalize claim vendor, check if (vendor, date) pair is in the set

4. **Determine decision:** If FIN-008 fails, refuse with "FIN-008". If FIN-003 fails (and not duplicate), refuse with "FIN-003". If all pass, approve with "AUTO-001". Otherwise, manager review with "".

5. **Return result:** Dictionary with `decision`, `decided_by`, and `checks` list.
