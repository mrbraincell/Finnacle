# Requirement Verification Questions - Module 3a

## Question 1: How should the tool handle CSV parsing errors?

If the expense_claims.csv file is missing or malformed, what should the tool do?

**Options:**
- A. Raise an exception and let the MCP framework handle it
- B. Return an empty list of claims
- C. Log the error to stderr and return an empty list
- D. Other (please describe)

**Recommended:** C

**Why:** This matches the tool's pattern of logging to stderr and gracefully handling edge cases. The desk can continue working even if the data file has issues.

[Answer]: C

---

## Question 2: What format should dates use in the returned JSON?

The CSV has dates like "2026-12-07". Should the tool return them in the same format?

**Options:**
- A. Yes, return dates as strings in YYYY-MM-DD format (matching CSV format)
- B. Convert to ISO 8601 with time (YYYY-MM-DDTHH:MM:SSZ)
- C. Convert to Unix timestamps
- D. Other (please describe)

**Recommended:** A

**Why:** The tests expect "2026-12-07" format, and the prompt specifies "dates as YYYY-MM-DD". Keep it simple and match the source data.

[Answer]: A

---

## Question 3: Should the tool validate that the asker_id exists in employees.csv?

When an employee ID like "E999" is provided, should we check if it's a real employee?

**Options:**
- A. No, just return an empty list if no claims match (simple and fast)
- B. Yes, raise an error if the employee ID doesn't exist in employees.csv
- C. Yes, but log a warning to stderr and return empty list
- D. Other (please describe)

**Recommended:** A

**Why:** The test `test_an_unknown_employee_gets_no_claims` expects an empty list for E999. No need to read employees.csv at all—just filter claims by employee_id.

[Answer]: A

---

## Question 4: How should amounts be represented in the JSON?

The CSV has amounts like "4200" (presumably meaning 4200 rupees). How should these appear in the returned JSON?

**Options:**
- A. As numbers (4200) with a note in the description that amounts are in rupees
- B. As strings with currency symbol ("₹4200")
- C. As numbers with a separate currency field
- D. Other (please describe)

**Recommended:** A

**Why:** Keep the data type simple (numbers) and document the unit (rupees) in the tool's description for the AI model. The tests will check the data structure.

[Answer]: A

---

## Question 5: What should the empty input Pydantic model look like?

The tool must accept no inputs. How should we enforce this?

**Options:**
- A. Create an empty Pydantic model: `class GetMyExpenseClaimsInput(BaseModel): pass`
- B. Don't use a Pydantic model at all, just define the function with `ctx: Context` only
- C. Use `class GetMyExpenseClaimsInput(BaseModel):` with an explicit check that rejects extra fields
- D. Other (please describe)

**Recommended:** A

**Why:** This matches the existing pattern in the codebase and Pydantic will automatically reject any fields passed to an empty model. Simple and explicit.

[Answer]: A

---

## Question 6: Where should the CSV reading code live?

Should we create a separate module for data access, or put the CSV reading directly in the tool function?

**Options:**
- A. Put CSV reading logic directly in the tool function (simple, one place)
- B. Create a separate `claims_data.py` module with a function like `get_claims_for(employee_id)`
- C. Create a general `data_loader.py` that handles all CSV files
- D. Other (please describe)

**Recommended:** A

**Why:** This is a small, focused tool. The CSV reading logic is straightforward (read, filter by employee_id, sort by date). Keep it in one place unless you're asked to build infrastructure for future modules.

[Answer]: A

---

## Assumptions

Based on the prompt, tests, and existing code, I'm making these assumptions:

1. **CSV structure is stable:** The columns in expense_claims.csv won't change during this module.
2. **Path to CSV:** The file is at `data/expense_claims.csv` relative to the project root (same as employees.csv).
3. **Status field:** Claims have a "status" field (pending, approved, rejected) that we return as-is without filtering.
4. **Sort order:** "Newest first" means sort by `submitted_on` date descending (most recent submission first).
5. **Logger configuration:** The logger is already configured by FastMCP to write to stderr, so we just use `logger.info()` or `logger.error()`.
6. **Context parameter:** The `ctx: Context` parameter will be automatically injected by FastMCP and doesn't appear in the tool's input schema.

Please confirm these assumptions are correct, or let me know what needs adjustment.
