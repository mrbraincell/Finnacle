# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill the body of `call_gemini(message_text, system_instruction)` function (lines after the docstring).

**What stays the same:**
- All imports at the top
- `MODEL_NAME = "gemini-3.5-flash-lite"`
- `GeminiAPIError` class definition
- The `@traceable` decorator line above the function
- The function signature and docstring

**What we add:**
- Tenacity `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- Function body that:
  - Records start time
  - Creates Gemini client with API key from environment
  - Calls `generate_content()` with model, contents, and config
  - Extracts response text (or "" if missing)
  - Extracts token counts from `usage_metadata` (default to 0 if missing)
  - Calculates duration
  - Returns the structured dict
- Exception handling: if all 3 retries fail, raise `GeminiAPIError`

### 2. No other files change
The execution plan checklist requires that `main.py`, `handler.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` remain unchanged.

## Tests to Write

No new test files needed. The existing `tests/test_module1.py` has 7 tests that cover all requirements:
1. Returns the answer text
2. Returns real token counts
3. Sends correct parameters to API
4. Reports duration
5. Retries on failure
6. Gives up after 3 attempts
7. Live test with real Gemini (skipped by default)

If we want to add extra tests (like testing the default-to-zero behavior for missing token counts), we would create `tests/test_module1_extra.py`, but this is optional and not required for completion.

## Tests to Run

After implementing the code:

1. **Unit tests:** `uv run pytest tests/test_module1.py`
   - Expected: 6 passed, 1 skipped (the live test)

2. **CLI integration test:** `uv run ask.py "What is FinnacleDesk?" --as E012`
   - Expected: JSON response with reply text and usage showing input_tokens > 0, output_tokens > 0, total_tokens > 0

3. **System check:** `uv run check.py`
   - Expected: 7/7 checks PASS

4. **Chat page route test:** POST to `/api/chat` using TestClient (this is included in check.py's check_chat_endpoint)

## What We Will Not Do

- Not modifying any given files (handler, main, tests, UI)
- Not adding logging of the API key
- Not changing library versions in `pyproject.toml`
- Not changing the `@traceable` decorator or its parameters
- Not adding features beyond the basic call (no streaming, no image support, no conversation history - those come in later modules)
- Not implementing custom retry logic (we use tenacity's decorators)
- Not adding error handling for specific error types (we retry all exceptions)

## Implementation Order

1. Add the `@retry` decorator to `call_gemini()`
2. Implement the function body with timing, API call, and response extraction
3. Run unit tests to verify behavior with fake client
4. Run CLI test to verify real Gemini integration
5. Run full system check
