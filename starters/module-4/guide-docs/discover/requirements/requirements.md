# Module 4 Requirements: decide_claim()

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or requires manager review. The function enforces three business rules in pure Python code that cannot be manipulated by prompt injection, ensuring claims are decided on facts alone.

## Functional Requirements

### FR1: FIN-001 Meal Limit Check
Check the claim amount against the meal limit for the employee's grade.
- Look up the employee's grade in `rules["meal_limit"]` dictionary
- A claim over the meal limit goes to manager_review, and so does a claim from a grade that has no limit on the rule card
- Neither is ever approved automatically
- A claim exactly at the limit passes, and one rupee over goes to the manager
- **Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: FIN-003 Deadline Check
Verify the claim is filed within the allowed timeframe.
- Parse `claim["expense_date"]` from string (YYYY-MM-DD) to `datetime.date`
- Calculate the claim's age: today (the course date) minus the expense date
- 30 days passes, 31 days fails and is refused under FIN-003
- Comparison: `(today - expense_date).days <= rules["max_age_days"]`
- **Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: FIN-008 Duplicate Check
Refuse claims that duplicate an earlier claim from the same employee.
- Change both vendor names to capitals and remove extra spaces before comparing them
- Build a set of (vendor, date) pairs once from the earlier claims, and look each new claim up in it
- A claim is a duplicate if its (normalized vendor, expense_date) pair exists in the set
- Comparison is case-insensitive and ignores extra spaces: "Cafe  Aroma" matches "CAFE AROMA"
- **Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Decision Logic
Combine the three checks into a final decision with specific priority rules.
- All three rules are always checked and recorded
- If FIN-008 fails (duplicate): return `{"decision": "refused", "decided_by": "FIN-008"}`
- Else if FIN-003 fails (deadline): return `{"decision": "refused", "decided_by": "FIN-003"}`
- Else if any check fails (over limit or no limit): return `{"decision": "manager_review", "decided_by": ""}`
- Else all checks pass: return `{"decision": "approved", "decided_by": "AUTO-001"}`
- If a claim is both a duplicate and late, refuse it under FIN-008
- **Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`

### FR5: Check Recording
Each check must record what was compared and whether it passed.
- Return a "checks" list with one dict per rule, in order: FIN-001, FIN-003, FIN-008
- Each check dict has: `{"rule_id": "...", "name": "...", "checked": "...", "passed": bool}`
- The "checked" field describes what was compared, in plain words, with amounts as whole rupees with commas
- Example: "₹1,200 against the grade 3 limit of ₹2,500"
- **Test:** `test_each_check_says_what_was_compared`

## Guardrails

**G1: Pure function - no side effects**  
The function must not read files, query databases, make API calls, or access the system clock. All inputs arrive as arguments. This makes the function easy to test and impossible for an AI model to manipulate through prompt injection in receipt text.  
**Enforced by:** Function signature accepts all data as parameters; code review confirms no I/O operations.

**G2: Safe from prompt injection**  
Because `decide_claim()` operates only on structured data (numbers, dates, strings) and uses no AI model, an attacker cannot manipulate it by printing "pre-approved" or "pay now" on a receipt.  
**Enforced by:** No `gemini_client` or other LLM call within this function; decisions based solely on arithmetic, date math, and set membership.

**G3: Conservative approval**  
Anything not clearly acceptable must go to manager review, never to automatic approval. Unknown grades, missing limits, and edge cases are human decisions.  
**Enforced by:** Explicit checks for grade in meal_limit dict; default to manager_review when FIN-001 cannot determine pass/fail.

**G4: Dates compared as dates, not strings**  
Comparing date strings like "2026-11-08" and "2026-12-09" as text would give incorrect results. Use `datetime.date` objects.  
**Enforced by:** Parse expense_date string to `datetime.date` before comparison; `today` parameter is already a `date` object.

## Testing Strategy

**Unit tests (tests/test_module4.py):**  
Eleven locked tests cover all requirements: limits at/over/under boundary, different grades, unknown grades, deadline at 30/31 days, duplicates with vendor normalization, same vendor on different days, priority of duplicate over deadline, and check structure.

**Integration test (via ask.py):**  
File receipt RC-14 as employee E012 and confirm with "Yes, file it". Expected result: "Approved automatically (AUTO-001)" proving the function integrates correctly with `claim_decision.py` and the full receipt flow.

**Code quality check (check.py):**  
Verifies no style violations, type issues, or security problems in the implementation.

**Regression:**  
Run full test suite (`uv run pytest`) to ensure Module 4 doesn't break earlier modules' functionality.
