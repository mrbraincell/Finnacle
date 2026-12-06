# Code Generation Plan - Module 3a

## Steps

- [x] **Step 1:** Add import for `csv` module and `Path` from `pathlib` to `finnacle_mcp_server/server.py`

- [x] **Step 2:** Create empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with `pass` body

- [x] **Step 3:** Add `@mcp.tool()` decorated function `get_my_expense_claims(ctx: Context) -> str` with comprehensive docstring describing inputs (none), outputs (JSON list of claims), and field formats (dates as YYYY-MM-DD, amounts in rupees)

- [x] **Step 4:** Inside the function, read `asker_id` from metadata using `getattr(ctx.request_context.meta, "asker_id", None)`

- [x] **Step 5:** Check if `asker_id` is `None` and raise `ValueError` with message "No asker provided in request metadata" if true

- [x] **Step 6:** Log the call using `logger.info("get_my_expense_claims called by %s", asker_id)`

- [x] **Step 7:** Add try-except block to read `data/expense_claims.csv` using `csv.DictReader`, filter rows where `employee_id == asker_id`, convert `amount` to int, and collect into a list

- [x] **Step 8:** Sort the claims list by `submitted_on` in descending order (newest first)

- [x] **Step 9:** Return the claims as JSON using `json.dumps(claims, ensure_ascii=False)`

- [x] **Step 10:** Add except clause to catch file/CSV errors, log to stderr with `logger.error()`, and return empty list as JSON `"[]"`

- [x] **Step 11:** Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass

- [x] **Step 12:** Run `uv run tools_check.py --as E017` and verify it shows only EXP-0033

- [x] **Step 13:** Run `uv run tools_check.py --as E012` and verify it shows EXP-0031 and EXP-0027 in that order

- [x] **Step 14:** Run `uv run check.py` and verify all checks pass

## Notes

- The function signature matches the existing `search_handbook` pattern: decorated with `@mcp.tool()`, takes only `ctx: Context`, returns `str` (JSON)
- The empty Pydantic model enforces zero inputs - FastMCP will reject any arguments the model tries to pass
- The `asker_id` read pattern matches the existing `asker_id_from()` helper function's approach
- CSV reading uses Python's standard library `csv.DictReader` for clean row parsing
- Error handling logs to stderr and returns valid JSON (empty list) so the desk stays functional
- All verification steps match the success criteria from the module prompt
