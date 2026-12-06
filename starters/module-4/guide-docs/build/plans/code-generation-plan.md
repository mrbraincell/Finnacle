# Code Generation Plan: Module 4

## File: claim_rules.py

### Step 1: Add helper function to normalize vendor names
- [x] Create `_normalize_vendor(vendor: str) -> str` function
- [x] Strip leading/trailing whitespace
- [x] Convert to uppercase for case-insensitive comparison
- [x] Replace multiple consecutive spaces with a single space using `" ".join(vendor.split())`
- [x] Return the normalized string

**Why:** Vendor matching must be case-insensitive and ignore extra spaces, so "Cafe  Aroma" matches "CAFE AROMA". Building this once as a helper keeps the main logic clean.

---

### Step 2: Add helper function to format rupee amounts
- [x] Create `_format_rupees(amount: float) -> str` function
- [x] Format as whole number if no decimal places (e.g., 2500.0 → "₹2,500")
- [x] Format with two decimal places if needed (e.g., 2500.50 → "₹2,500.50")
- [x] Use Python's `:,.0f` or `:,.2f` format specifiers for comma separators
- [x] Return formatted string with rupee symbol

**Why:** The "checked" field must show amounts "as whole rupees with commas" like "₹1,200". A helper function ensures consistent formatting across all checks.

---

### Step 3: Build the duplicate detection set
- [x] At the start of `decide_claim()`, create an empty set called `earlier_set`
- [x] Loop through each claim in `earlier_claims`
- [x] For each claim, normalize the vendor and get the expense_date
- [x] Add tuple `(normalized_vendor, expense_date)` to the set
- [x] This set enables O(1) duplicate lookups

**Why:** Building the set once upfront means each duplicate check is a single fast lookup, regardless of how many earlier claims exist. This is more efficient than comparing the new claim against each earlier claim individually.

---

### Step 4: Parse the expense date
- [x] Import `datetime.date` if not already imported (already in the file)
- [x] Parse `claim["expense_date"]` string to a `date` object using `datetime.date.fromisoformat()`
- [x] Store as `expense_date` variable

**Why:** Dates must be compared as date objects, not strings. The string "2026-11-08" vs "2026-12-09" won't give correct date arithmetic.

---

### Step 5: Implement FIN-001 Meal Limit Check
- [x] Get the employee's grade from `claim["grade"]`
- [x] Look up the grade in `rules["meal_limit"]` dictionary
- [x] If grade not in dictionary or grade is empty string, set `passed_fin001 = False` and limit = None
- [x] Otherwise, compare `claim["amount"] <= limit`
- [x] Build the "checked" string showing amount vs limit for the grade, using `_format_rupees()`
- [x] Create check dict: `{"rule_id": "FIN-001", "name": "Meal expense limit", "checked": "...", "passed": bool}`
- [x] Append to checks list

**Why:** This is the first rule. Claims over the limit or with unknown grades must not be auto-approved. The "checked" field must clearly show what was compared.

---

### Step 6: Implement FIN-003 Deadline Check
- [x] Calculate claim age: `age_days = (today - expense_date).days`
- [x] Get max allowed age: `max_age = rules["max_age_days"]`
- [x] Check if `age_days <= max_age`
- [x] Build the "checked" string describing the expense date, age in days, and the limit
- [x] Create check dict: `{"rule_id": "FIN-003", "name": "Filing deadline", "checked": "...", "passed": bool}`
- [x] Append to checks list

**Why:** Claims older than 30 days are refused under FIN-003. We calculate the actual age and record it in the check for transparency.

---

### Step 7: Implement FIN-008 Duplicate Check
- [x] Normalize the current claim's vendor using `_normalize_vendor(claim["vendor"])`
- [x] Create a tuple `(normalized_vendor, claim["expense_date"])`
- [x] Check if this tuple exists in `earlier_set`
- [x] Build the "checked" string showing the vendor and date being checked
- [x] Create check dict: `{"rule_id": "FIN-008", "name": "Duplicate claim", "checked": "...", "passed": bool}`
- [x] Append to checks list

**Why:** Duplicates are refused with the highest priority. The set lookup is O(1) and the normalization ensures "Cafe Aroma" matches "CAFE  AROMA".

---

### Step 8: Determine the final decision with priority rules
- [x] Initialize `decision = "approved"` and `decided_by = "AUTO-001"`
- [x] Check if FIN-008 failed (duplicate): if so, set `decision = "refused"` and `decided_by = "FIN-008"`
- [x] Else check if FIN-003 failed (late): if so, set `decision = "refused"` and `decided_by = "FIN-003"`
- [x] Else check if any check failed: if so, set `decision = "manager_review"` and `decided_by = ""`
- [x] The order matters: duplicates override deadline refusals, refusals override manager review

**Why:** The tests specify this priority. If a claim is both duplicate and late, FIN-008 wins. Any other failure (over limit, no limit) goes to manager review, never approval.

---

### Step 9: Return the result
- [x] Return dictionary with three keys: `{"decision": decision, "decided_by": decided_by, "checks": checks}`
- [x] Remove the `raise NotImplementedError()` line

**Why:** This is the contract specified in the docstring and verified by the tests.

---

## Verification After Implementation

After completing all steps:
1. Run `uv run pytest tests/test_module4.py -v` to verify all 11 tests pass
2. Run `uv run pytest` to ensure no regression in earlier modules
3. Run `uv run check.py` to verify code quality
4. Test integration: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`
