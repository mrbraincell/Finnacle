# Execution Plan - Module 3a

## Files to Change

### 1. finnacle_mcp_server/server.py
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Add empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` to enforce no inputs
- Add `@mcp.tool()` decorated function `get_my_expense_claims(ctx: Context) -> str`
- Read `asker_id` from `ctx.request_context.meta` using `getattr()`
- Raise error if `asker_id` is `None`
- Read and parse `data/expense_claims.csv` using Python's `csv` module
- Filter claims where `employee_id` matches `asker_id`
- Sort by `submitted_on` date descending (newest first)
- Convert numeric `amount` field from string to int
- Return JSON string with `json.dumps()`
- Log the call to stderr using `logger.info()`
- Handle CSV errors with try-except, log to stderr, return empty list

**Why only this file:** The prompt specifies only `server.py` changes. The existing pattern in `search_handbook` shows everything needed. No new modules required.

## Tests

### Existing tests (locked, will not change)
- `tests/test_module3a.py` - 7 tests covering all requirements
  - Tool exists
  - Employee sees only own claims
  - Claims sorted newest first
  - All fields present in correct format
  - No inputs accepted
  - No asker is refused
  - Unknown employee gets empty list

### New tests (optional, if time permits)
None planned. The locked tests cover all functional requirements and guardrails completely.

## What Will Not Be Done

1. **No separate data access module** - CSV reading stays in the tool function. Simple and focused for this single tool.

2. **No employee validation** - Won't check if `asker_id` exists in `employees.csv`. Just return empty list if no claims match.

3. **No changes to mcp_runtime.py** - Already passes `asker_id` in metadata correctly.

4. **No changes to handler.py** - Module 3a only adds the tool. Module 3b (later) will build the agent that decides when to call it.

5. **No changes to locked test file** - `tests/test_module3a.py` stays exactly as given.

6. **No caching or optimization** - Read CSV fresh on each call. Performance is fine for the small dataset (6 claims).

7. **No validation of claim data** - Return CSV data as-is, trusting the source file is well-formed.

## Verification Steps

After implementation:
1. Run `uv run pytest tests/test_module3a.py` - all 7 tests must pass
2. Run `uv run tools_check.py --as E017` - should list only EXP-0033
3. Run `uv run tools_check.py --as E012` - should list EXP-0031 and EXP-0027 in that order
4. Run `uv run check.py` - all checks must pass

## Summary

This is a focused change: one tool function in one file. The implementation follows the existing `search_handbook` pattern exactly, reads identity from secure system metadata, and enforces privacy by accepting zero inputs from the AI model.
