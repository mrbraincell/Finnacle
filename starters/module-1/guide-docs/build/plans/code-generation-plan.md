# Code Generation Plan - Module 1

## Step 1: Add the retry decorator to call_gemini()
- [x] Import `retry` from tenacity at the top (already imported, verify it's there)
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator line above the existing `@traceable` line

**Why:** Tenacity handles the retry logic automatically. It will catch any exception from the function body, wait with exponential backoff (1s, 2s, 4s max), and retry up to 3 times total. If all attempts fail, it re-raises the last exception, which we'll catch and convert to GeminiAPIError.

## Step 2: Set up timing measurement
- [x] Import `time` module at the top (already imported, verify it's there)
- [x] Add `start_time = time.time()` as the first line in the function body

**Why:** We measure wall-clock time from when the function starts to when it returns. This includes all API calls and retry waits, giving the true user experience duration.

## Step 3: Create the Gemini client
- [x] Add `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`

**Why:** The client needs the API key from the environment to authenticate with Google's servers. We use `os.getenv()` to read it securely without hardcoding.

## Step 4: Call the generate_content API
- [x] Create the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Make the API call: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`

**Why:** This is the core call to Gemini. The `model` parameter selects which Gemini model to use, `contents` is the user's question, and `config` with `system_instruction` tells Gemini its role (like "You are FinnacleDesk").

## Step 5: Extract the reply text
- [x] Add `reply_text = getattr(response, 'text', "")`

**Why:** The response object has a `.text` attribute with Gemini's answer. Using `getattr()` with a default of `""` safely handles cases where text might be missing, returning an empty string instead of crashing.

## Step 6: Extract token counts from usage_metadata
- [x] Get the usage metadata: `usage = getattr(response, 'usage_metadata', None)`
- [x] Extract counts with defaults:
  ```python
  input_tokens = getattr(usage, 'prompt_token_count', 0) if usage else 0
  output_tokens = getattr(usage, 'candidates_token_count', 0) if usage else 0
  total_tokens = getattr(usage, 'total_token_count', 0) if usage else 0
  ```

**Why:** Gemini includes token counts in `usage_metadata`. We read these exact values for LangSmith's cost tracking. If any field is missing, we default to 0 (which signals "no data") rather than crashing or inventing numbers.

## Step 7: Calculate duration
- [x] Add `duration = time.time() - start_time`

**Why:** Subtract the start time from current time to get elapsed seconds. This shows how long the entire call took, including any retries.

## Step 8: Return the structured result
- [x] Return dict with three keys:
  ```python
  return {
      "reply": reply_text,
      "usage_metadata": {
          "input_tokens": input_tokens,
          "output_tokens": output_tokens,
          "total_tokens": total_tokens
      },
      "duration": duration
  }
  ```

**Why:** The handler expects this exact structure. The `@traceable` decorator reads `usage_metadata` to send token counts to LangSmith.

## Step 9: Wrap the entire function body in try-except
- [x] Add `try:` before the client creation
- [x] Add `except Exception as e:` after the return statement
- [x] In the except block, raise: `raise GeminiAPIError(f"Gemini API unavailable after 3 attempts: {str(e)}")`

**Why:** If all 3 retry attempts fail, tenacity re-raises the last exception. We catch it and convert to `GeminiAPIError` so the handler can show a friendly message to the user.

## Step 10: Remove the NotImplementedError line
- [x] Delete the line `raise NotImplementedError("Module 1: fill in call_gemini()")`

**Why:** This placeholder was there to show the function isn't implemented yet. Our new code replaces it.

## Implementation Notes
- The `@retry` decorator goes **above** the `@traceable` decorator (decorators are applied bottom-to-top, so retry wraps the whole traceable function)
- All imports (`time`, `os`, `genai`, `types`, `retry`, etc.) are already at the top of the file
- The function signature and docstring don't change
- No logging of the API key - we only pass it to `genai.Client()`
