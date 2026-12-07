# Module 5: Execution Plan

## Files to Change

### 1. `links.py` (modify)
Implement the four functions that are currently stubs:
- `sign()` - HMAC-SHA256 signature generation
- `make_token()` - Assemble token with signature
- `check_token()` - Validate token format, signature, and expiry
- `record_decision()` - Atomic database update with "first click wins"

**Changes:** Replace each `raise NotImplementedError(...)` with working implementation.

**No other application files will be modified.** All other files (`approvals.py`, `approval_pages.py`, `claims_store.py`) are given and work as-is.

## Tests to Write

No new test files. The locked test file `tests/test_module5.py` already contains all required tests:
- Signature format and correctness
- Token creation and parsing
- Format validation (bad structure, wrong key, altered characters)
- Expiry boundary conditions
- Atomic decision recording (first click wins, second changes nothing)

If I identify edge cases during implementation that aren't covered, I may create `tests/test_module5_extra.py` for supplementary tests, but the locked tests are sufficient.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module5.py` - all 9 tests must pass
2. **Regression tests:** `uv run pytest` - all existing tests from earlier modules must still pass
3. **Manual terminal test:** `uv run approvals.py list` - should show waiting claim(s) with Approve/Reject links
4. **Manual decision test:** `uv run approvals.py decide "<link>"` - first call records decision, second call reports already recorded
5. **Code quality:** `uv run check.py` - all checks must pass

## What I Will Not Do

- Change any file other than `links.py`
- Modify the locked test file `tests/test_module5.py`
- Add logging, printing, or any exposure of the secret key
- Add defensive checks beyond what the tests require (e.g., validating decision is "approve" or "reject" - `approvals.py` ensures this)
- Optimize for performance beyond straightforward implementation
- Add configuration or make the signature algorithm pluggable
- Create user documentation or API documentation beyond code comments

## Implementation Order

1. Implement `sign()` - foundational for all token operations
2. Implement `make_token()` - depends on `sign()`
3. Implement `check_token()` - depends on `sign()` for validation
4. Implement `record_decision()` - independent, database-focused
5. Run all tests and verify success criteria
