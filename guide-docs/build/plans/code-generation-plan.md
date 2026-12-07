# Module 5 Code Generation Plan

## Steps

- [x] **Step 1:** Add imports at the top of `links.py`
  - Import `hmac` for HMAC signature generation
  - Import `hashlib` for SHA256 hash algorithm
  - Import `re` for validating token format with regex

- [x] **Step 2:** Implement `sign(payload, key)` function
  - Create HMAC object: `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
  - Return the signature as hex: `.hexdigest()`
  - This produces a 64-character lowercase hex string

- [x] **Step 3:** Implement `make_token(claim_id, decision, expires_at, key)` function
  - Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
  - Call `sign(payload, key)` to get the signature
  - Return the complete token: `f"{payload}.{signature}"`

- [x] **Step 4:** Implement `check_token(token, key, now)` function - Part A: Validation
  - Strip whitespace and split the token on dots
  - Check there are exactly 4 parts; if not, return `("invalid", "", "")`
  - Extract: `claim_id, decision, expiry_str, provided_signature = parts`
  - Validate claim_id matches pattern `EXP-\d+` using regex
  - Validate decision is either `"approve"` or `"reject"`
  - Validate expiry_str is all digits
  - Validate provided_signature is exactly 64 hex characters (all in `[0-9a-f]`)
  - If any validation fails, return `("invalid", "", "")`

- [x] **Step 5:** Implement `check_token(token, key, now)` function - Part B: Signature verification
  - Convert expiry_str to integer: `expires_at = int(expiry_str)`
  - Reconstruct the payload from first three parts: `payload = f"{claim_id}.{decision}.{expires_at}"`
  - Compute the expected signature: `expected_signature = sign(payload, key)`
  - Compare signatures using `hmac.compare_digest(expected_signature, provided_signature)`
  - If signatures don't match, return `("invalid", "", "")`

- [x] **Step 6:** Implement `check_token(token, key, now)` function - Part C: Expiry check
  - Check if token is expired: `if now >= expires_at:`
  - If expired, return `("expired", claim_id, decision)`
  - If not expired, return `("ok", claim_id, decision)`

- [x] **Step 7:** Implement `record_decision(conn, claim_id, new_status)` function
  - Execute the guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
  - Pass parameters: `(new_status, claim_id)`
  - Get the cursor and check `cursor.rowcount`
  - Return `True` if `rowcount == 1` (first click succeeded)
  - Return `False` if `rowcount == 0` (claim already decided or not waiting)
  - Do not call `conn.commit()` (caller manages the transaction)

- [x] **Step 8:** Run `uv run pytest tests/test_module5.py` and verify all tests pass

- [x] **Step 9:** Run `uv run pytest` to verify no regressions in earlier modules

- [x] **Step 10:** Run `uv run approvals.py list` to check for waiting claims

- [x] **Step 11:** Run `uv run approvals.py decide "<approve_link>"` twice to verify "first click wins"

- [x] **Step 12:** Run `uv run check.py` to verify all linters and security checks pass
