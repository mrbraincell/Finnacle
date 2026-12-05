# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send questions to Google's Gemini API and return answers with accurate token counts and timing. The function must handle temporary failures with automatic retries, ensuring FinnacleDesk remains reliable even when the AI service is under load.

## Functional Requirements

### FR1: Call Gemini API with message and system instruction
Create a Gemini client using the API key from environment variable `GEMINI_API_KEY`, then call `client.models.generate_content()` with:
- `model=MODEL_NAME` (the given constant "gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, message text, and system instruction are passed correctly.

### FR2: Extract and return the reply text
Read the response's `.text` attribute. If it's missing or empty, return `""` as the reply.

**Test:** `test_it_returns_the_answer` checks that the returned dict has a `reply` key with the response text.

### FR3: Extract and return real token counts
Read `usage_metadata` from the response object and extract:
- `prompt_token_count` → `input_tokens`
- `candidates_token_count` → `output_tokens`  
- `total_token_count` → `total_tokens`

If any count is missing, default to 0. These counts feed LangSmith's cost tracking, so they must never be invented or estimated.

**Test:** `test_it_returns_the_real_token_counts` verifies the returned dict has `usage_metadata` with all three token counts matching the response.

### FR4: Measure and return call duration
Record the time when the function starts and when it finishes (after all retries), then return the difference in seconds as `duration`. This shows employees how long their question took.

**Test:** `test_it_reports_how_long_the_call_took` checks that `duration` is a number ≥ 0.

### FR5: Retry on failure with exponential backoff
If the API call raises any exception, retry up to 3 attempts total. Use tenacity's decorators:
- `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`

The wait times grow: first retry waits 1 second, second retry waits 2 seconds (capped at 4). After 3 failed attempts, raise `GeminiAPIError` with a brief message like "Gemini API unavailable after 3 attempts."

**Tests:** 
- `test_a_failure_is_retried` verifies a single failure triggers one retry
- `test_it_gives_up_after_three_attempts` verifies three failures raise `GeminiAPIError` and make exactly 3 attempts

### FR6: Return structured result
Return a dict with three keys:
```python
{
    "reply": str,  # the answer text, or ""
    "usage_metadata": {
        "input_tokens": int,
        "output_tokens": int,
        "total_tokens": int
    },
    "duration": float  # seconds
}
```

**Test:** All tests implicitly verify this structure by accessing these keys.

## Guardrails

### G1: API key security
The API key must only be read from the environment variable, never logged, printed to console, or written to any file.

**Enforcement:** Use `os.getenv("GEMINI_API_KEY")` only. No print statements, no logging of the key value. The logger is configured to show INFO level, but we never log the key itself.

**Verification:** Manual review of code, plus the finish checklist runs `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` to detect any leaked keys in staged files.

### G2: Don't modify given code
The `@traceable` decorator, imports, `MODEL_NAME`, `GeminiAPIError`, and the function signature must remain unchanged. Handler, tests, and other modules are locked.

**Enforcement:** Only edit the body of `call_gemini()` function (after the docstring, before the existing `raise NotImplementedError`).

**Verification:** Execution plan checklist confirms only `gemini_client.py` changes.

### G3: Use real token counts, never estimates
LangSmith's cost calculation depends on accurate token counts from Gemini's response.

**Enforcement:** Read `usage_metadata` fields directly from the response object. Default to 0 if missing, but never calculate, estimate, or hard-code non-zero values.

**Verification:** `test_it_returns_the_real_token_counts` ensures the values match what Gemini returned.

## Testing Strategy

**Unit tests (fake Gemini):** `tests/test_module1.py` uses `FakeClient` to simulate API responses, so all tests run without an API key:
- Normal success case
- Token count extraction
- Request parameters
- Duration measurement  
- Single retry on transient error
- Giving up after 3 failures

**Live test (real Gemini):** `test_live_gemini_answers` calls the real API when `RUN_LIVE=1`, verifying end-to-end integration.

**Integration test via CLI:** `uv run ask.py "What is FinnacleDesk?" --as E012` sends a real question and prints the reply with token counts, proving the full chain works (CLI → handler → call_gemini → Gemini → response).

**System check:** `uv run check.py` runs 7 checks including calling Gemini, verifying the whole desk is operational.

## Success Criteria
1. All unit tests pass: `uv run pytest tests/test_module1.py` shows "passed" (live test skipped)
2. CLI returns a real answer with token counts > 0: `uv run ask.py "What is FinnacleDesk?" --as E012`
3. All system checks pass: `uv run check.py` shows 7/7 PASS
