# Module 5: Requirement Verification Questions

## Assumptions

Based on the given files and tests, I am making these assumptions:

1. **Token format is fixed:** The token form `claim_id.decision.expiry.signature` is defined by the given code and tests, so I will follow it exactly.

2. **HMAC-SHA256 produces 64 hex characters:** The signature will be HMAC-SHA256 (32 bytes = 64 hex characters in lowercase).

3. **Claim IDs match the pattern EXP-NNNN:** Based on the test file using "EXP-0035" and the context mentioning RC-10 (which will be filed as an expense claim with an EXP ID).

4. **Decision values are "approve" or "reject":** These are the only two decisions the manager can make, based on `approvals.py` DECISIONS dictionary.

5. **Expiry is seconds since Unix epoch (UTC):** The `expires_at` parameter is an integer representing seconds since 1970-01-01 00:00:00 UTC.

6. **Empty strings for invalid tokens:** When `check_token()` returns "invalid", the claim_id and decision should be empty strings.

7. **Race condition safety:** Two simultaneous clicks must be handled safely by the database's guarded UPDATE, not by application-level locking.

## Questions

I have no questions at this stage. The given files, tests, and task description provide a complete specification for the four functions. The docstrings in `links.py` define the exact contract, and `tests/test_module5.py` shows the expected behavior in detail.

If any of the assumptions above are incorrect, please let me know and I will adjust the requirements accordingly.

[Answer]: (Please confirm the assumptions are correct, or note any changes needed)
