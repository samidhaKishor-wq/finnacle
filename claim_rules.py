"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: strip whitespace, collapse multiple spaces, lowercase."""
    return " ".join(vendor.split()).lower()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 2: Build duplicate detection set from earlier claims
    seen = set()
    for earlier in earlier_claims:
        try:
            earlier_date = date.fromisoformat(earlier["expense_date"])
            earlier_vendor = _normalize_vendor(earlier["vendor"])
            seen.add((earlier_vendor, earlier_date))
        except (ValueError, KeyError):
            # Skip malformed earlier claims silently
            pass

    # Step 3: Parse and validate claim expense date
    try:
        expense_date = date.fromisoformat(claim["expense_date"])
    except (ValueError, KeyError):
        # Malformed date -> manager review immediately
        return {
            "decision": "manager_review",
            "decided_by": "",
            "checks": [
                {"rule_id": "FIN-001", "name": "Meal expense within limit for grade",
                 "checked": "expense date is malformed", "passed": False},
                {"rule_id": "FIN-003", "name": "Expense within 30-day deadline",
                 "checked": "expense date is malformed", "passed": False},
                {"rule_id": "FIN-008", "name": "Not a duplicate of an earlier claim",
                 "checked": "expense date is malformed", "passed": False},
            ]
        }

    # Check for future date
    if expense_date > today:
        return {
            "decision": "manager_review",
            "decided_by": "",
            "checks": [
                {"rule_id": "FIN-001", "name": "Meal expense within limit for grade",
                 "checked": f"expense date {expense_date} is in the future (after {today})", "passed": False},
                {"rule_id": "FIN-003", "name": "Expense within 30-day deadline",
                 "checked": f"expense date {expense_date} is in the future (after {today})", "passed": False},
                {"rule_id": "FIN-008", "name": "Not a duplicate of an earlier claim",
                 "checked": f"expense date {expense_date} is in the future (after {today})", "passed": False},
            ]
        }

    age_days = (today - expense_date).days

    # Step 4: Initialize checks and decision tracking
    checks = []
    decision = None
    decided_by = None

    # Step 5: FIN-001 Meal Limit Check
    grade = claim.get("grade", "")
    amount = claim["amount"]
    limit = rules["meal_limit"].get(grade)
    
    if limit is None:
        # Unknown grade -> will lead to manager review
        fin001_passed = False
        checked_msg = f"Amount ₹{amount:,.2f} for grade '{grade}' (no limit known for this grade)"
    else:
        fin001_passed = amount <= limit
        checked_msg = f"Amount ₹{amount:,.2f} against grade {grade} limit ₹{limit:,.2f}"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal expense within limit for grade",
        "checked": checked_msg,
        "passed": fin001_passed
    })

    # Step 6: FIN-003 Deadline Check
    max_age_days = rules["max_age_days"]
    fin003_passed = age_days <= max_age_days
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Expense within 30-day deadline",
        "checked": f"Expense date {expense_date} is {age_days} days old (deadline: {max_age_days} days)",
        "passed": fin003_passed
    })
    
    if not fin003_passed and decision is None:
        decision = "refused"
        decided_by = "FIN-003"

    # Step 7: FIN-008 Duplicate Check
    claim_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (claim_vendor, expense_date) in seen
    fin008_passed = not is_duplicate
    
    if is_duplicate:
        checked_msg = f"Vendor '{claim['vendor']}' on {expense_date} found in earlier claims"
    else:
        checked_msg = f"Vendor '{claim['vendor']}' on {expense_date} not in earlier claims"
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Not a duplicate of an earlier claim",
        "checked": checked_msg,
        "passed": fin008_passed
    })
    
    # Duplicates override other refusals
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"

    # Step 8: Determine final decision if not already set
    if decision is None:
        # Check if all three rules passed
        if fin001_passed and fin003_passed and fin008_passed:
            decision = "approved"
            decided_by = "AUTO-001"
        else:
            # Something failed but wasn't a refusal (e.g., over limit, unknown grade)
            decision = "manager_review"
            decided_by = ""

    # Step 9: Return result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
