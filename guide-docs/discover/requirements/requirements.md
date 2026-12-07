# Module 5: Requirements

## Goal
Implement four functions in `links.py` to create and validate signed approval links with HMAC-SHA256 signatures, ensuring that manager decisions on expense claims are tamper-proof and recorded atomically with "first click wins" behavior.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
`sign(payload, key)` creates a cryptographic signature using HMAC-SHA256. The function takes a payload string (UTF-8 encoded) and a 32-byte secret key, returning the signature as 64 lowercase hexadecimal characters.

**Test:** Unit test `test_the_signature_is_hmac_sha256_in_hex` verifies the signature format, determinism (same input produces same output), and key sensitivity (different keys produce different signatures).

### FR2: Token Creation
`make_token(claim_id, decision, expires_at, key)` assembles a token in the format `claim_id.decision.expires_at.signature`, where the signature covers the first three parts joined by dots. The expiry is an integer (Unix timestamp).

**Test:** Unit test `test_a_good_link_works` verifies the token format has four dot-separated parts and that `check_token()` accepts it.

### FR3: Token Validation - Format and Signature
`check_token(token, key, now)` validates a token's structure and signature. It returns `("invalid", "", "")` if:
- The token doesn't have exactly four dot-separated parts
- The claim ID doesn't match pattern `EXP-\d+` (one or more digits)
- The decision is not "approve" or "reject"
- The expiry is not 1-12 digits
- The signature is not exactly 64 lowercase hexadecimal characters
- The signature doesn't match when recomputed with the provided key

**Test:** Unit tests `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`, and `test_a_badly_formed_token_is_refused` verify these conditions.

### FR4: Token Validation - Expiry
`check_token(token, key, now)` returns `("expired", claim_id, decision)` when the token is well-formed and correctly signed, but `now >= expires_at`. Otherwise, for a valid non-expired token, it returns `("ok", claim_id, decision)`.

**Test:** Unit test `test_an_expired_link_is_refused` checks that tokens at or past their expiry timestamp are rejected as expired.

### FR5: Atomic Decision Recording
`record_decision(conn, claim_id, new_status)` updates the claim's status and sets `decided_by = 'manager'` only if the claim is currently in `manager_review` status. The function executes one UPDATE statement with `WHERE claim_id = ? AND status = 'manager_review'`, then returns `True` if the row was updated (first click) or `False` if no row was changed (already decided).

**Test:** Unit tests `test_the_first_click_records_the_decision`, `test_a_second_click_changes_nothing`, and `test_a_claim_that_is_not_waiting_is_never_changed` verify the atomic behavior and that the function never changes a claim that's not waiting.

## Guardrails

### G1: Timing-Safe Signature Comparison
Signatures must be compared using `hmac.compare_digest()`, never with `==`. String comparison with `==` takes different amounts of time depending on where the first mismatch occurs, allowing an attacker to guess the signature byte by byte. `hmac.compare_digest()` takes constant time regardless of input, preventing timing attacks.

**Enforcement:** Code review confirms all signature comparisons use `hmac.compare_digest()`. The requirement is explicit in the module rules and checklist.

### G2: Race-Free Decision Recording
Two simultaneous clicks must not both succeed. The database UPDATE includes `status = 'manager_review'` in its WHERE clause, so only the first execution changes the row. We never read the status separately and then write, because two threads could both read `manager_review` before either writes.

**Enforcement:** `record_decision()` executes a single UPDATE and checks `cursor.rowcount`. No SELECT precedes the UPDATE. Unit tests verify that a second call returns `False` and doesn't change the status.

### G3: No Transaction Side Effects
`record_decision()` must not commit or rollback. The caller (`approvals.py`) manages the transaction, running multiple operations (the UPDATE and logging to `approval_requests`) atomically.

**Enforcement:** Code review confirms `record_decision()` has no `conn.commit()` or `conn.rollback()` calls. The function signature and docstring make clear it's a transaction participant, not a transaction owner.

### G4: Strict Token Format
Tokens with any structural deviation are invalid. This includes wrong number of parts, non-hex characters in the signature, mixed case in hex, or malformed claim IDs. Strict validation reduces the attack surface and prevents subtle bugs from lenient parsing.

**Enforcement:** `check_token()` validates each part's format with explicit checks (regex for claim ID, decision in a fixed set, expiry as digits, signature as 64 hex chars). The unit tests cover format violations comprehensively.

## Success Criteria

1. All tests in `tests/test_module5.py` pass, verifying signature generation, token creation, validation logic, and atomic decision recording.

2. All existing tests continue to pass (`uv run pytest`), confirming no regression in earlier modules.

3. Manual test via `uv run approvals.py list` shows approval links for a waiting claim.

4. Manual test via `uv run approvals.py decide "<link>"` records the decision on first call and reports "already recorded" on second call.

5. `uv run check.py` passes, confirming code quality and style.
