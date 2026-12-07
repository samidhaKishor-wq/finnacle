# Requirements Verification Questions

## Question 1: Check order priority
When both FIN-003 (deadline) and FIN-008 (duplicate) fail, which refusal should take precedence?

**Options:**
- A. FIN-003 (deadline) — refuse the late claim first
- B. FIN-008 (duplicate) — refuse the duplicate first (recommended)
- C. Either is acceptable

**Recommendation:** B. The test `test_a_duplicate_wins_over_the_deadline` explicitly checks this: when both fail, `decided_by` should be "FIN-008". This makes sense because a duplicate is a clearer violation—the same receipt was already filed—while age is just a timing issue.

**Reason:** The test file shows duplicates should take precedence over deadline violations.

[Answer]: B


## Question 2: What if expense_date is in the future?
If `expense_date` is after `today`, should we:

**Options:**
- A. Fail FIN-003 (treat as invalid)
- B. Pass FIN-003 (it's not old, so it's within 30 days)
- C. Send to manager_review regardless (recommended)
- D. Other (please describe)

**Recommendation:** C. The docstring says "anything not clearly fine goes to manager_review." A future-dated expense is suspicious and not clearly fine, though the tests don't cover this edge case.

**Reason:** A future expense date suggests data entry error or fraud and needs human review.

[Answer]: C


## Question 3: Empty or malformed expense_date
If `expense_date` is empty, None, or not a valid date string, should we:

**Options:**
- A. Raise an exception
- B. Send to manager_review (recommended)
- C. Treat the date check as failed (refused by FIN-003)
- D. Other (please describe)

**Recommendation:** B. The function should be defensive. An invalid date means the claim is not clearly fine, so it goes to manager review. The tests use valid dates, but production code should handle bad input gracefully.

**Reason:** Defensive coding for safety-critical financial logic.

[Answer]: B


## Question 4: Grade comparison — case sensitivity
Should grade matching be case-sensitive (grade "3" vs "3" is exact), or should we normalize grades?

**Options:**
- A. Exact match only (case-sensitive) (recommended)
- B. Normalize to lowercase or uppercase first
- C. Trim whitespace but keep case
- D. Other (please describe)

**Recommendation:** A. The docstring describes grade as 'a text such as "3"' and the rule_card.csv shows grades as "1", "2", "3" (numbers as strings). The tests use exact strings like `grade="1"` and `grade=""`. Exact matching is safest.

**Reason:** Grades are simple numeric strings in the test data; no normalization seems needed.

[Answer]: A


## Question 5: Vendor normalization details
For duplicate detection, vendors should match "ignoring capitals and extra spaces." Should we also:

**Options:**
- A. Only normalize case and collapse multiple spaces, nothing else (recommended)
- B. Also strip leading/trailing whitespace
- C. Also remove punctuation (e.g., "Café Aroma" vs "Cafe Aroma")
- D. Other (please describe)

**Recommendation:** B. The test shows `claim(vendor="Cafe  Aroma ")` (with trailing space and double space) matching `"CAFE AROMA"`. We should strip leading/trailing spaces and collapse internal spaces, then compare case-insensitively.

**Reason:** The test explicitly includes trailing space and double internal space, so normalization should handle both.

[Answer]: B


## Question 6: Check result format
Each check needs `rule_id`, `name`, `checked`, and `passed`. What level of detail should `checked` include?

**Options:**
- A. Just the values compared: "₹2500 against limit ₹2500"
- B. Values plus context: "Amount ₹2500 against grade 3 limit ₹2500" (recommended)
- C. Minimal: "2500 vs 2500"
- D. Other (please describe)

**Recommendation:** B. The test `test_each_check_says_what_was_compared` verifies that `check["checked"]` exists and is truthy. Clear, human-readable descriptions help with debugging and audit trails in a financial system.

**Reason:** Financial decisions need clear audit trails showing exactly what was compared.

[Answer]: B


---

## Assumptions

1. **Date parsing**: `expense_date` arrives as a string in "YYYY-MM-DD" format and we convert it to `datetime.date` using `date.fromisoformat()`.

2. **Meal limits are complete**: The three grades "1", "2", "3" in `rules["meal_limit"]` are the only valid grades. Any other grade (including empty string) means no known limit, so the claim goes to manager review.

3. **Earlier claims are trusted**: The `earlier_claims` list is already filtered to this employee and contains valid vendor strings and date strings.

4. **Amount is always a number**: The `amount` field in `claim` arrives as a float or int, never as a string or None.

5. **Rules are always present**: `rules["meal_limit"]` and `rules["max_age_days"]` are always provided and valid.

6. **All three checks run**: Even if FIN-001 fails, we still run FIN-003 and FIN-008 to build the complete `checks` list, though the first refusal determines the final decision.
