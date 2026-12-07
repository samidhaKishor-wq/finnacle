# Module 5 Execution Plan

## Files to Change

### `links.py` (modify)
Fill in the four empty functions:

1. **`sign(payload, key)`** - Create HMAC-SHA256 signature
   - Import `hmac` and `hashlib` at the top of the file
   - Compute HMAC-SHA256 of payload (UTF-8 encoded) with the key
   - Return as 64 lowercase hex characters

2. **`make_token(claim_id, decision, expires_at, key)`** - Build a signed token
   - Join the first three parts with dots: `f"{claim_id}.{decision}.{expires_at}"`
   - Call `sign()` on that string
   - Return the payload with the signature appended: `f"{payload}.{signature}"`

3. **`check_token(token, key, now)`** - Validate a token
   - Split the token on dots; check there are exactly 4 parts
   - Validate the form: claim ID matches `EXP-\d+`, decision is `approve` or `reject`, expiry is digits, signature is 64 hex characters
   - Reconstruct the payload (first three parts joined by dots)
   - Compute the expected signature with `sign()`
   - Compare signatures using `hmac.compare_digest()` (constant-time comparison)
   - If signature doesn't match or form is invalid: return `("invalid", "", "")`
   - Check expiry: if `now >= expires_at`, return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **`record_decision(conn, claim_id, new_status)`** - Execute guarded UPDATE
   - Execute: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Use parameters: `(new_status, claim_id)`
   - Check the row count using `cursor.rowcount`
   - Return `True` if row count is 1 (first click), `False` if 0 (already decided)
   - Do not commit (the caller manages the transaction)

## Tests to Run

1. **`uv run pytest tests/test_module5.py`** - Run the locked unit tests for Module 5
   - All 10 tests must pass

2. **`uv run pytest`** - Run all tests including earlier modules
   - Verify no regressions

3. **`uv run approvals.py list`** - Show waiting claims with links
   - Should display Sneha's RC-10 (filed in Module 4) with Approve and Reject links
   - If no claim is waiting, file RC-10 first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`

4. **`uv run approvals.py decide "<approve_link>"`** - Test deciding a claim
   - First run: should print "Decision recorded: approved"
   - Second run (same link): should print "Decision already recorded"

5. **`uv run check.py`** - Run linters and security checks
   - All checks must pass

## What Will Not Be Done

- No changes to any other files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py` are given and locked)
- No creation of new test files (the locked tests provide complete coverage)
- No modification of the token format (it's defined by the given code)
- No addition of logging or debugging output (the functions are pure utilities)
- No work on the web UI (the pages in `approval_pages.py` are already complete)
