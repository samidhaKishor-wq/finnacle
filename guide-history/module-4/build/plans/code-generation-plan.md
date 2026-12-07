# Module 4 Code Generation Plan

## File: `claim_rules.py`

### Step 1: Helper function for vendor normalization
- [x] Write `_normalize_vendor(vendor: str) -> str` helper function
  - Strip leading/trailing whitespace
  - Replace multiple consecutive spaces with single space
  - Convert to lowercase
  - Return normalized string

### Step 2: Build duplicate detection set
- [x] At start of `decide_claim()`, create empty set `seen`
- [x] Loop through `earlier_claims`
  - Parse each `expense_date` to `datetime.date` using `date.fromisoformat()`
  - Normalize each `vendor` using `_normalize_vendor()`
  - Add `(normalized_vendor, date_obj)` tuple to `seen` set

### Step 3: Parse and validate claim expense date
- [x] Try to parse `claim["expense_date"]` to `datetime.date` using `date.fromisoformat()`
- [x] If parsing fails or date is in the future (> `today`), prepare to return manager_review
- [x] Calculate `age_days = (today - expense_date).days`

### Step 4: Initialize checks list and decision variables
- [x] Create empty `checks = []` list
- [x] Initialize `decision = None` and `decided_by = None` to track first failure

### Step 5: FIN-001 Meal Limit Check
- [x] Get `grade = claim["grade"]`
- [x] Look up `limit = rules["meal_limit"].get(grade)`
- [x] Check if `limit is None` (unknown grade)
  - If unknown, this will lead to manager_review
- [x] Check if `claim["amount"] <= limit` (when limit exists)
- [x] Build check dict with:
  - `rule_id`: "FIN-001"
  - `name`: "Meal expense within limit for grade"
  - `checked`: String showing amount, grade, and limit (or "no limit" if unknown)
  - `passed`: True if limit exists and amount <= limit, False otherwise
- [x] Append check to `checks` list
- [x] If check failed and this is first failure, note it (but don't set decision yet—duplicates take precedence)

### Step 6: FIN-003 Deadline Check
- [x] Check if expense date is valid (not future, not malformed)
- [x] Check if `age_days <= rules["max_age_days"]`
- [x] Build check dict with:
  - `rule_id`: "FIN-003"
  - `name`: "Expense within 30-day deadline"
  - `checked`: String showing expense date, age in days, and deadline
  - `passed`: True if age_days <= max_age_days, False otherwise
- [x] Append check to `checks` list
- [x] If check failed and this is first failure, set `decision = "refused"` and `decided_by = "FIN-003"`

### Step 7: FIN-008 Duplicate Check
- [x] Normalize the claim's vendor using `_normalize_vendor(claim["vendor"])`
- [x] Check if `(normalized_vendor, expense_date)` is in `seen` set
- [x] Build check dict with:
  - `rule_id`: "FIN-008"
  - `name`: "Not a duplicate of an earlier claim"
  - `checked`: String showing vendor and date, whether found in earlier claims
  - `passed`: True if NOT in seen set, False if duplicate found
- [x] Append check to `checks` list
- [x] If check failed (duplicate), override any previous decision: set `decision = "refused"` and `decided_by = "FIN-008"` (duplicates take precedence)

### Step 8: Determine final decision
- [x] If `decision` is already set to "refused", keep it (from FIN-003 or FIN-008)
- [x] Else check if all three checks have `passed: True`:
  - If yes: `decision = "approved"`, `decided_by = "AUTO-001"`
  - If no: `decision = "manager_review"`, `decided_by = ""`
- [x] Handle edge cases (unknown grade, future date, malformed date): ensure they lead to manager_review

### Step 9: Return result
- [x] Return dictionary with three keys:
  - `"decision"`: the decision string
  - `"decided_by"`: the rule_id string (or "" for manager_review)
  - `"checks"`: the list of check dicts

### Step 10: Handle edge cases gracefully
- [x] Add try-except around date parsing to catch `ValueError` and return manager_review
- [x] Check for future dates and return manager_review
- [x] Ensure malformed or missing data leads to manager_review, not exceptions
