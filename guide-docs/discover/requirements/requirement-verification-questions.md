# Module 5: Requirement Verification Questions

## Question 1: Token validation strictness
When checking a token's format, should we reject tokens with:
- Extra dots beyond the four parts?
- Leading/trailing whitespace after stripping?
- Mixed case in the signature (e.g., "A3" instead of "a3")?

**Options:**
- A) Reject any deviation from the exact format: `claim_id.decision.expiry.signature` (four parts, 64 lowercase hex signature)
- B) Accept tokens with extra dots or characters if the first four parts are valid
- C) Accept case-insensitive signatures (convert to lowercase before comparing)
- D) Other (please describe)

**Recommended:** A
**Reason:** Strict validation reduces the attack surface. If we're lenient with format, we might accidentally accept malformed or manipulated tokens.

[Answer]: A

---

## Question 2: Claim ID pattern enforcement
The tests use claim IDs like "EXP-0035". Should `check_token()` validate that claim IDs match the pattern `EXP-\d+`?

**Options:**
- A) Yes, enforce the pattern in `check_token()` and reject tokens with invalid claim ID formats
- B) No, `check_token()` only validates signature and expiry; the claim ID format is the caller's concern
- C) Warn but accept tokens with non-standard claim IDs
- D) Other (please describe)

**Recommended:** B
**Reason:** The tests explicitly check for the pattern, but `check_token()`'s job is signature and expiry validation. If the claim ID doesn't exist, the database query will return no rows.

[Answer]: B

---

## Question 3: Expiry boundary condition
When `now` equals `expires_at` exactly, should the token be considered expired or valid?

**Options:**
- A) Expired (now >= expires_at means expired)
- B) Valid (only now > expires_at means expired)
- C) Other (please describe)

**Recommended:** A
**Reason:** The test `test_an_expired_link_is_refused` checks that a token with `expires_at = NOW` is expired when checked at `NOW`, which confirms the boundary is inclusive.

[Answer]: A

---

## Question 4: Race condition during "first click wins"
If two clicks arrive simultaneously and both execute `record_decision()` at the same moment, the guarded UPDATE ensures only one succeeds. Should we:

**Options:**
- A) Use `UPDATE ... WHERE status = 'manager_review'` and check `cursor.rowcount == 1` to determine if this was the first click
- B) Use a database lock or transaction isolation level stronger than default
- C) Read the status first, then update (simpler but allows race conditions)
- D) Other (please describe)

**Recommended:** A
**Reason:** The rules explicitly state "one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first." The rowcount method is atomic and handles races correctly.

[Answer]: A

---

## Question 5: Signature comparison timing safety
To prevent timing attacks where an attacker measures how long comparison takes to guess the signature byte by byte:

**Options:**
- A) Use `hmac.compare_digest()` for constant-time comparison
- B) Use `==` for simplicity (timing attacks are not a concern for local-only links)
- C) Use `hmac.compare_digest()` and add random delay to further obscure timing
- D) Other (please describe)

**Recommended:** A
**Reason:** The rules explicitly require `hmac.compare_digest`, never `==`. Even for local-only links, following security best practices is important for learning.

[Answer]: A

---

## Question 6: Transaction management in `record_decision()`
The function receives a connection and must not commit. Should it:

**Options:**
- A) Execute the UPDATE and return True/False based on rowcount; let the caller commit or rollback
- B) Execute the UPDATE and call `conn.commit()` only if rowcount is 1
- C) Start its own transaction with `BEGIN IMMEDIATE` before the UPDATE
- D) Other (please describe)

**Recommended:** A
**Reason:** The rules state "`record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction." The function should not manage transactions at all.

[Answer]: A

---

## Assumptions

1. The claim ID, decision, and expiry in a token are trusted inputs from `approvals.py`, which validates them before calling `make_token()`.

2. The secret key is exactly 32 bytes (256 bits), as created by `approvals.py` with `secrets.token_bytes(32)`.

3. The expiry timestamp is always a positive integer (Unix seconds since 1970), never negative or non-numeric.

4. The `claims` table schema has `status TEXT` and `decided_by TEXT` columns as shown in `claims_store.py`.

5. Only tokens with decision = "approve" or "reject" are created by `approvals.py`; we don't need to validate the decision value in `check_token()` beyond what's in the token.
