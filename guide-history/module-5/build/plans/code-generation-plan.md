# Module 5: Code Generation Plan

## Step 1: Implement `sign()` function
- [x] Import `hmac` and `hashlib` modules at the top of `links.py`
- [x] Encode the payload string to UTF-8 bytes
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Get the digest and convert to hexadecimal using `.hexdigest()`
- [x] Return the 64-character lowercase hex string
- [x] Verify: Run `pytest tests/test_module5.py::test_the_signature_is_hmac_sha256_in_hex`

## Step 2: Implement `make_token()` function
- [x] Join the first three parts: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign()` with the joined payload and the key
- [x] Return the full token: `f"{payload}.{signature}"`
- [x] Verify: Run `pytest tests/test_module5.py::test_a_good_link_works`

## Step 3: Implement `check_token()` function - Structure validation
- [x] Split the token by "." into parts
- [x] Check if there are exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract claim_id, decision, expiry_str, provided_signature from parts
- [x] Validate claim_id matches regex `^EXP-\d+$`; if not, return `("invalid", "", "")`
- [x] Validate decision is "approve" or "reject"; if not, return `("invalid", "", "")`
- [x] Validate expiry_str is 1-12 digits; if not, return `("invalid", "", "")`
- [x] Validate provided_signature is exactly 64 lowercase hex characters; if not, return `("invalid", "", "")`
- [x] Verify: Run `pytest tests/test_module5.py::test_a_badly_formed_token_is_refused`

## Step 4: Implement `check_token()` function - Signature validation
- [x] Reconstruct the payload: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute the expected signature using `sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(provided_signature, expected_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Verify: Run `pytest tests/test_module5.py::test_a_changed_letter_is_refused`
- [x] Verify: Run `pytest tests/test_module5.py::test_a_link_signed_with_another_key_is_refused`

## Step 5: Implement `check_token()` function - Expiry validation
- [x] Convert expiry_str to integer: `expires_at = int(expiry_str)`
- [x] Check if `now >= expires_at`; if true, return `("expired", claim_id, decision)`
- [x] Otherwise, return `("ok", claim_id, decision)`
- [x] Verify: Run `pytest tests/test_module5.py::test_an_expired_link_is_refused`

## Step 6: Implement `record_decision()` function
- [x] Execute UPDATE query: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Bind parameters: `(new_status, claim_id)`
- [x] Get the cursor result from `conn.execute()`
- [x] Check `cursor.rowcount`: if 1, return `True`; if 0, return `False`
- [x] Verify: Run `pytest tests/test_module5.py::test_the_first_click_records_the_decision`
- [x] Verify: Run `pytest tests/test_module5.py::test_a_second_click_changes_nothing`
- [x] Verify: Run `pytest tests/test_module5.py::test_a_claim_that_is_not_waiting_is_never_changed`

## Step 7: Run all tests
- [x] Run `pytest tests/test_module5.py` - all 9 tests must pass
- [x] Run `pytest` - all tests including earlier modules must pass
- [x] Run `check.py` - all quality checks must pass

## Step 8: Manual verification
- [x] Run `uv run approvals.py list` - verify waiting claim with Approve/Reject links
- [x] Copy the Approve link
- [x] Run `uv run approvals.py decide "<link>"` - verify "Decision recorded: approved"
- [x] Run the same command again - verify "Decision already recorded"
