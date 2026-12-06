# Requirement Verification Questions: Module 3a

## Q1: Error handling for missing asker
When a call arrives with no `asker_id` in the meta (meaning the system didn't identify who is asking), what should the tool do?

**Options:**
- A. Return an empty list of claims (safest, no data leaked)
- B. Raise an error that includes the word "asker" so it's clear what's missing ✓ **RECOMMENDED**
- C. Log a warning and return empty list
- D. Other (please describe)

**Why B:** An error makes it clear that something is misconfigured. Silently returning empty claims could hide a problem in the calling code. The test file expects an error with "asker" in the message.

[Answer]: B

---

## Q2: Date format in returned claims
The CSV has dates like "2026-12-07". Should the tool return them as-is or transform them?

**Options:**
- A. Return exactly as stored in CSV: "2026-12-07" (YYYY-MM-DD) ✓ **RECOMMENDED**
- B. Transform to a different format like "07-Dec-2026"
- C. Return as Unix timestamp
- D. Other (please describe)

**Why A:** The rule says "dates as YYYY-MM-DD" in the tool description. The CSV already has this format, so no transformation needed.

[Answer]: A

---

## Q3: Sorting order
The requirement says "newest first". Which date field determines newest?

**Options:**
- A. `expense_date` — when the expense happened ✓ **RECOMMENDED**
- B. `submitted_on` — when the claim was filed
- C. `claim_id` — assuming higher IDs are newer
- D. Other (please describe)

**Why A:** An employee asking "what are my recent claims" typically means recent expenses, not recent submissions. The test checks that E012's claims come back as EXP-0031, EXP-0027, and looking at the CSV, EXP-0031 has expense_date 2026-12-02 while EXP-0027 has 2026-11-20, so newest expense_date comes first.

[Answer]: A

---

## Q4: Unknown employee handling
If the `asker_id` is provided but doesn't match any employee (like "E999" in the test), what should happen?

**Options:**
- A. Return an empty list ✓ **RECOMMENDED**
- B. Raise an error "unknown employee"
- C. Return all claims (absolutely not — security violation)
- D. Other (please describe)

**Why A:** The test expects `claims_for("E999") == []`. An employee with no claims is valid. We don't want to leak whether an employee ID exists.

[Answer]: A

---

## Q5: Amount field format
The CSV has amounts like "650" and "4200". How should these be returned?

**Options:**
- A. As integers: 650, 4200 ✓ **RECOMMENDED**
- B. As strings: "650", "4200"
- C. As floats with two decimals: 650.00, 4200.00
- D. Other (please describe)

**Why A:** The CSV values are whole numbers. Python's CSV reader returns them as strings, so we'll convert to int. The tool description says "amounts in rupees" but doesn't specify decimal format, and the data has no decimals.

[Answer]: A

---

## Q6: Fields to include
The CSV has these fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Should all be returned?

**Options:**
- A. Return all eight fields ✓ **RECOMMENDED**
- B. Omit decided_by (internal detail)
- C. Omit employee_id (the asker already knows their own ID)
- D. Other (please describe)

**Why A:** The test checks for all eight fields. An employee might need decided_by to understand who approved or could approve their claim.

[Answer]: A

---

## Assumptions

1. **CSV file location:** The expense claims are in `data/expense_claims.csv` relative to the project folder.

2. **CSV format:** The file has a header row, is comma-separated, and uses UTF-8 encoding.

3. **No database:** This module reads the CSV directly. A production system would use a database, but that's out of scope.

4. **Employee ID matching:** The `employee_id` column in the CSV exactly matches the `asker_id` from the meta (both use format like "E012").

5. **No pagination:** The tool returns all matching claims. If an employee has 100 claims, all 100 come back. Pagination would be added in a later module if needed.

6. **Static data:** The CSV doesn't change while the tool runs. In production you'd handle concurrent updates, but here we can read it once per call.

Please fill in [Answer]: for each question (A, B, C, D, or describe another option). I'll use your answers to write the requirements document.
