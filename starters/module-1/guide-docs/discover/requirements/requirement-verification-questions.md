# Requirement Verification Questions - Module 1

## Question 1: Error handling scope
When Gemini returns an error (like 503 overload or 429 rate limit), should we retry on **all** exceptions, or only specific ones?

**Options:**
- A) Retry on all exceptions from the generate_content call
- B) Retry only on specific HTTP errors (503, 429, 500)
- C) Retry only on RuntimeError (as the test shows)
- D) Other (please describe)

**Recommendation:** A - The tests use RuntimeError, but real Gemini can throw various exceptions. Retrying all exceptions from the API call is safest for reliability.

**Reasoning:** A service desk should handle any temporary failure gracefully. The 3-attempt limit prevents infinite loops.

[Answer]: A

---

## Question 2: Response text extraction
If Gemini returns no text (empty response), should we return an empty string or treat it as an error?

**Options:**
- A) Return empty string "" for reply field (let handler decide what to show)
- B) Raise GeminiAPIError if text is missing
- C) Return a default message like "No response"
- D) Other (please describe)

**Recommendation:** A - Return empty string. The handler already has logic for responses, so let it handle empty replies consistently.

**Reasoning:** The test expects `reply` to exist, and the docstring says `""` if there is none.

[Answer]: A

---

## Question 3: Duration measurement
Should the duration include retry waits, or only the actual API call time?

**Options:**
- A) Include everything: all attempts and waits between them
- B) Only the successful call's time
- C) Sum of all attempt times, excluding waits
- D) Other (please describe)

**Recommendation:** A - Include all time from start to finish. This shows the employee how long their question actually took.

**Reasoning:** The user experience is "I waited X seconds for an answer." Retry delays are part of that experience.

[Answer]: A

---

## Question 4: Logging during retries
Should we log each retry attempt, or stay silent and only log the final result?

**Options:**
- A) Log each attempt with INFO level (helps debugging)
- B) Log only warnings when retrying
- C) No logging (let tenacity handle it)
- D) Other (please describe)

**Recommendation:** C - The existing logger is already configured, and tenacity can log retries if needed. Keep the implementation simple.

**Reasoning:** Logs are for debugging, not required functionality. The tests don't check for logs.

[Answer]: C

---

## Question 5: Token count validation
If Gemini's usage_metadata is missing or has None values, should we raise an error or use zeros?

**Options:**
- A) Raise GeminiAPIError (token counts are required)
- B) Default to 0 for any missing count
- C) Retry the call (treat as transient error)
- D) Other (please describe)

**Recommendation:** B - Default to 0. LangSmith needs numbers, and 0 clearly signals "no data" rather than crashing.

**Reasoning:** The test provides clean token counts, but defensive code is safer. Zero is better than a crash.

[Answer]: B

---

## Question 6: Tenacity retry configuration
The rule specifies `wait_exponential(multiplier=1, min=1, max=4)`. Should we also set `exponential_max` or any other parameters?

**Options:**
- A) Use exactly: stop_after_attempt(3), wait_exponential(multiplier=1, min=1, max=4)
- B) Add before_sleep logging callback
- C) Add reraise=True for clarity
- D) Other (please describe)

**Recommendation:** A - Follow the specification exactly. The defaults for other parameters are fine.

**Reasoning:** The rule is specific about these parameters. Keep it simple and match the requirement.

[Answer]: A

---

## Assumptions
1. The `genai.Client` and `generate_content` API match the structure shown in the rules (I'll verify with the actual library if needed)
2. The response object has `.text` attribute for the reply and `.usage_metadata` with the three token count fields
3. All token counts are integers (or can be cast to int)
4. The `@traceable` decorator automatically reads `usage_metadata` from the returned dict
5. Environment variable `GEMINI_API_KEY` exists when running (checked by `check.py`)
