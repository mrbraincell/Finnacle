# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py`
**Action:** Implement the `decide_claim()` function  
**Reason:** This is the single deliverable for Module 4. The function is currently a stub that raises `NotImplementedError`.

**What will be added:**
- Helper function to normalize vendor names (uppercase, collapse spaces)
- Helper function to format rupee amounts with commas (e.g., "₹2,500")
- Build a set of (normalized_vendor, date) pairs from `earlier_claims` for O(1) duplicate lookup
- Implement FIN-001: check claim amount against grade's meal limit
- Implement FIN-003: calculate claim age in days, compare to max_age_days
- Implement FIN-008: check if (normalized_vendor, expense_date) is in the duplicate set
- Collect all three checks with rule_id, name, checked description, and passed boolean
- Determine final decision based on priority: FIN-008 refusal > FIN-003 refusal > manager_review > AUTO-001 approval
- Return the complete result dict

## Tests to Run

### 1. Module 4 unit tests
**Command:** `uv run pytest tests/test_module4.py -v`  
**Purpose:** Verify all 11 locked tests pass, covering each rule and edge case

### 2. Full test suite
**Command:** `uv run pytest`  
**Purpose:** Ensure Module 4 doesn't break earlier modules (regression test)

### 3. Integration test via ask.py
**Commands:**
1. `uv run ask.py --receipt receipts/RC-14.png --as E012`
2. `uv run ask.py "Yes, file it" --as E012`

**Expected result:** "Approved automatically (AUTO-001)"  
**Purpose:** Test the complete flow from receipt reading through claim decision to approval

### 4. Code quality check
**Command:** `uv run check.py`  
**Purpose:** Verify no style violations, type errors, or security issues

## What We Will NOT Do

- **Not changing any given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, and `tests/test_module4.py` remain unchanged
- **Not adding any AI calls:** The function stays pure Python with no LLM integration
- **Not reading files or database inside decide_claim():** All data arrives as function arguments
- **Not adding new dependencies:** The implementation uses only Python standard library (`datetime` module)
- **Not changing the function signature:** The docstring contract is the specification
- **Not adding extra features:** No logging, no caching, no configuration beyond what the requirements specify

## Implementation Approach

**Single unit of work:** Fill in the `decide_claim()` function in `claim_rules.py`. This is a focused change to one function in one file.

**Why this approach is safe:** 
- The function signature and return structure are defined by the locked tests
- Pure function with no side effects makes it easy to test and reason about
- The existing `claim_decision.py` already orchestrates the flow and adds desk-level guardrails
- Tests will immediately show if the implementation matches the specification
