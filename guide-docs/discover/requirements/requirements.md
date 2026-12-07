# Module 5 Requirements: Signed Links and First Click Wins

## Goal
Implement four functions in `links.py` to create and verify cryptographically signed approval tokens, and record the manager's decision with "first click wins" enforcement. A token cannot be forged or altered because it carries an HMAC-SHA256 signature made with a secret key. Only the first decision counts: if the manager clicks twice, the second click changes nothing, even if both arrive at the same moment.

## Functional Requirements

### FR1: Sign a Payload
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload (a string, encoded as UTF-8) using the secret key (bytes). The signature is returned as 64 lowercase hexadecimal characters.

**How it's enforced:** Use Python's `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()`.

**Test:** `test_the_signature_is_hmac_sha256_in_hex` checks that the signature for a known input matches the expected value, that different inputs or keys produce different signatures, and that all characters are hex digits.

### FR2: Make a Token
`make_token(claim_id, decision, expires_at, key)` builds a token in the form `claim_id.decision.expires_at.signature`. The signature is `sign()` applied to the first three parts joined by dots: for example, signing `"EXP-0035.approve.1800172800"`.

**How it's enforced:** Concatenate the three parts with dots, call `sign()` on that string, and append the signature as the fourth part.

**Test:** `test_a_good_link_works` verifies that a token starts with the correct claim ID and decision, has exactly three dots (four parts), and that `check_token()` accepts it.

### FR3: Check a Token
`check_token(token, key, now)` validates a token and returns `(outcome, claim_id, decision)`. The outcome is:
- `"invalid"` if the token has the wrong form (claim IDs match `EXP-NNNN`, decision is `approve` or `reject`, expiry is digits, signature is 64 hex characters) or if the signature doesn't match. Return `("invalid", "", "")`.
- `"expired"` if `now` is at or after the expiry timestamp. Return `("expired", claim_id, decision)`.
- `"ok"` if the form is correct, the signature matches, and `now` is before the expiry. Return `("ok", claim_id, decision)`.

Signatures must be compared with `hmac.compare_digest()`, never with `==`, so the time taken doesn't reveal how many characters of a forged signature were correct (a timing attack defense).

**How it's enforced:** Split the token on dots. Check that there are exactly four parts, the claim ID matches `EXP-\d+`, the decision is `approve` or `reject`, the expiry is digits, and the signature is 64 hex characters. Reconstruct the payload (first three parts joined by dots) and compute its signature. Compare with `hmac.compare_digest()`. Check that `now < expires_at` (integer comparison).

**Test:** `test_a_changed_letter_is_refused` verifies that changing any part of the token makes it invalid. `test_a_link_signed_with_another_key_is_refused` checks wrong keys are refused. `test_a_badly_formed_token_is_refused` checks malformed inputs. `test_an_expired_link_is_refused` checks expiry logic (including the boundary: expiry time itself is expired).

### FR4: Record the Decision
`record_decision(conn, claim_id, new_status)` records the manager's decision in the database if and only if the claim is still waiting for review. It returns `True` if this click was first, `False` if someone already decided.

**How it's enforced:** Execute one guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. Read the row count (`conn.total_changes` before and after, or use `cursor.rowcount`). If the row count is 1, this was the first click; if 0, someone already decided. The function does not commit; `approvals.py` manages the transaction.

**Test:** `test_the_first_click_records_the_decision` checks that the first call sets status to `approved` and `decided_by` to `manager`. `test_a_second_click_changes_nothing` verifies that a second call returns `False` and leaves the database unchanged. `test_a_claim_that_is_not_waiting_is_never_changed` checks that claims with other statuses are never modified.

## Guardrails

**G1: Cryptographic integrity.** A token cannot be forged or altered. Changing a single character (in the claim ID, decision, expiry, or signature) makes it invalid. A token signed with a different key is refused. This prevents an attacker from creating valid links without the secret key, or from turning a Reject link into an Approve link.

**Code enforcement:** `check_token()` verifies the HMAC-SHA256 signature using `hmac.compare_digest()`. Any mismatch returns `"invalid"`.

**G2: Timing attack resistance.** Comparing signatures with `==` can leak information: if the comparison stops at the first wrong character, an attacker can measure the time and discover how much of a forged signature was correct. Using `hmac.compare_digest()` prevents this by taking constant time regardless of where the mismatch occurs.

**Code enforcement:** `check_token()` uses `hmac.compare_digest(computed_signature, provided_signature)`, never `==`.

**G3: First click wins.** Only the first decision is recorded. If the manager clicks Approve twice, or Approve and then Reject, or two people click at the same moment, the first click sets the status and later clicks change nothing. This prevents confusion and ensures the audit trail is clear.

**Code enforcement:** `record_decision()` uses a guarded UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`. Two simultaneous clicks cannot both succeed because the first sets `status` to `approved` or `rejected`, so the second finds no row matching the WHERE clause. The row count (`cursor.rowcount` or change in `conn.total_changes`) tells whether this call was first.

**G4: No secrets in logs or commits.** The secret key in `data/approval.key` is never printed, logged, or committed. It's already in `.gitignore`. The functions accept the key as a parameter but do not access the file system.

**Code enforcement:** The functions in `links.py` receive the key as a `bytes` parameter and use it only for HMAC operations. They make no calls to `print()`, `logging`, or file I/O.

## How Requirements Are Tested

- **Unit tests:** `tests/test_module5.py` (locked) covers signature generation, token creation, all validation paths (good token, changed letter, wrong key, bad form, expired), and "first click wins" logic (first call succeeds, second fails, non-waiting claims unchanged).
- **Integration tests:** `uv run approvals.py list` shows a waiting claim with Approve and Reject links. `uv run approvals.py decide "<link>"` records the decision and prints "Decision recorded: approved". Running the same command again prints "Decision already recorded", proving the second click changed nothing.
- **Security check:** `uv run check.py` runs linters and security checks on the code.
