# Requirements Verification Questions

## Question 1: Duplicate check - vendor normalization
When comparing vendor names to find duplicates, should we only collapse extra spaces and ignore case, or should we also handle other variations like punctuation differences?

**A.** Only collapse extra spaces (e.g., "Cafe  Aroma" → "Cafe Aroma") and ignore case  
**B.** Also remove punctuation (e.g., "Cafe-Aroma" vs "Cafe Aroma")  
**C.** Also handle common abbreviations (e.g., "Pvt. Ltd." vs "Private Limited")  
**D.** Other (please describe)

**Recommended:** A - The task explicitly says "comparing vendors without regard to capitals or extra spaces", which suggests only these two transformations.

[Answer]: A

---

## Question 2: Check order and early termination
Should we stop checking rules after the first refusal, or should we always check all three rules and record the results?

**A.** Check all three rules every time and record all results, but let FIN-008 or FIN-003 override the decision if they fail  
**B.** Stop checking as soon as we hit a refusal condition  
**C.** Check FIN-001 and FIN-003 first, only check FIN-008 if those pass  
**D.** Other (please describe)

**Recommended:** A - The test `test_a_duplicate_wins_over_the_deadline` and the return type showing all checks suggest we should run all checks and record them, with refusals taking priority in a specific order.

[Answer]: A

---

## Question 3: Grade not found in meal_limit rules
When an employee's grade is not in the meal_limit dictionary (empty string, or a grade like "4" that has no limit), what should we record in the check?

**A.** Record the check as "passed: False" with the actual grade and note "no limit defined"  
**B.** Record the check as "passed: False" and show the grade and available grades  
**C.** Don't create a check entry at all, just go to manager_review  
**D.** Other (please describe)

**Recommended:** A - The test `test_no_known_limit_for_the_grade_goes_to_the_manager` expects this to result in manager_review, and the docstring says each check should show what was compared.

[Answer]: A

---

## Question 4: Date comparison edge case
For the 30-day deadline (FIN-003), if today is Dec 9 and the expense was on Nov 9, is that exactly 30 days (passes) or 31 days?

**A.** Nov 9 to Dec 9 is exactly 30 days and passes  
**B.** Nov 9 to Dec 9 is 31 days (inclusive counting) and fails  
**C.** Calculate the difference using `(today - expense_date).days <= 30`  
**D.** Other (please describe)

**Recommended:** C - This is the standard way to calculate date differences in Python. The test shows Nov 9 passes and Nov 8 fails when today is Dec 9, which is 30 days and 31 days respectively using `.days`.

[Answer]: C

---

## Question 5: Checks structure - what goes in "checked" field
What level of detail should the "checked" field contain for each rule?

**A.** Just the values compared, e.g., "₹2600 against limit ₹2500 for grade 3"  
**B.** The values and the result, e.g., "amount ₹2600 > limit ₹2500 (grade 3): fail"  
**C.** Minimal text, e.g., "2600 vs 2500"  
**D.** Other (please describe)

**Recommended:** A - The docstring says "checked: '<what was compared>'" which suggests we show the values being compared, not the result (that's in the "passed" field). The test `test_each_check_says_what_was_compared` confirms this.

[Answer]: A

---

## Assumptions

1. **Vendor normalization is case-insensitive and space-collapsed:** We will strip leading/trailing spaces, convert to uppercase (or lowercase), and replace multiple spaces with a single space.

2. **Date strings arrive in ISO format (YYYY-MM-DD):** The tests show dates as strings in this format, which we'll parse to `datetime.date` objects for comparison.

3. **Earlier claims list structure:** Each claim in `earlier_claims` has at least "vendor" and "expense_date" keys, as shown in `claim_decision.py`.

4. **Rules dict structure:** As seen in the tests, `rules["meal_limit"]` is a dict mapping grade strings to float amounts, and `rules["max_age_days"]` is an integer.

5. **Return structure:** The function returns a dict with "decision", "decided_by", and "checks" keys. Each check is a dict with "rule_id", "name", "checked", and "passed".

6. **Priority of refusals:** Based on test `test_a_duplicate_wins_over_the_deadline`, if both FIN-003 and FIN-008 would refuse, FIN-008 takes priority in the "decided_by" field.
