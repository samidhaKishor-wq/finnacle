# Module 4 Requirements: Claim Decision in Code

## Goal
Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate expense claims using three financial rules in plain Python. The decision must be made in code, not by AI, so it cannot be fooled by text on a receipt that tries to give orders.

## Functional Requirements

### FR1: FIN-001 Meal Limit Check
Check the claim amount against the meal limit for the employee's grade. The limits are: grade "1" ₹1500, grade "2" ₹2000, grade "3" ₹2500. A claim at or under the limit passes. A claim over the limit fails. If the grade has no known limit (including empty string), the claim goes to manager review—anything not clearly fine goes to a person, never to automatic approval.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### FR2: FIN-003 Deadline Check
Check that the expense is at most 30 days old. An expense exactly 30 days old passes; 31 days old fails and is refused with `decided_by` "FIN-003". Compare dates as `datetime.date` objects, never as text. If the expense date is in the future or malformed, the claim goes to manager review (defensive handling for safety-critical logic).

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

### FR3: FIN-008 Duplicate Detection
Refuse a claim if an earlier claim has the same vendor and expense date. Vendors match ignoring case and extra spaces: "Cafe  Aroma " (with trailing space and double internal space) matches "CAFE AROMA". Build a set of normalized (vendor, date) pairs once from `earlier_claims`, so each check is a single lookup. If a claim fails both FIN-003 and FIN-008, the duplicate refusal (FIN-008) takes precedence.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`.

### FR4: Decision Logic
Return `{"decision": ..., "decided_by": ..., "checks": [...]}`. If a duplicate, refuse with `decided_by` "FIN-008". If past the deadline, refuse with `decided_by` "FIN-003". If all three rules pass, approve with `decided_by` "AUTO-001". Otherwise (over limit, no known limit, future date, malformed data), send to manager review with `decided_by` ""—anything not clearly fine goes to a person.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`.

### FR5: Check Records
Each check records `rule_id`, `name`, `checked` (what was compared, with context), and `passed` (boolean). All three checks run even if one fails, to build a complete audit trail. The `checked` field shows the values and context: "Amount ₹2500 against grade 3 limit ₹2500".

**Test:** `test_each_check_says_what_was_compared`.

## Guardrails

**G1: Pure function.** `decide_claim()` makes no AI calls, reads no files, accesses no database, and uses no system clock. Everything it needs arrives as arguments. This makes the decision testable, auditable, and immune to prompt injection.

**Code enforcement:** The function signature accepts only `claim`, `rules`, `earlier_claims`, and `today` as arguments. The implementation uses only these values and standard library functions.

**G2: Refuse duplicates.** A claim with the same vendor and date as an earlier claim is always refused, even if the amount differs or the earlier claim was itself refused. This prevents an employee from filing the same receipt twice.

**Code enforcement:** FIN-008 runs for every claim. If the normalized (vendor, date) pair is in the earlier claims set, `passed` is False and `decision` is "refused".

**G3: Cautious approval.** Only claims that clearly pass all three rules are approved. Any ambiguity (no limit for the grade, future date, malformed data) goes to manager review, never to approval.

**Code enforcement:** The decision is "approved" only if all three checks have `passed: True` and the grade has a known limit. All other paths lead to "manager_review" or "refused".

## How Requirements Are Tested

- **Unit tests:** `tests/test_module4.py` covers all three rules, edge cases (exact limits, over-by-one, missing grade, duplicate priority), and check format.
- **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` approves the claim automatically with AUTO-001.
- **Full suite:** `uv run pytest` runs all tests including earlier modules.
- **Code quality:** `uv run check.py` verifies formatting, types, and linting.
