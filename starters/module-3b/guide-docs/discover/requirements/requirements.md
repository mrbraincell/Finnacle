# Requirements - Module 3b: Guard and Agent

## Goal
Add two privacy and cost guardrails to FinnacleDesk: a guard that blocks questions about other employees' data before any AI call, and an agent loop that stops after 4 AI calls to prevent runaway costs from confused models.

## Functional Requirements

### FR1: Guard - Refuse other employees' IDs
The guard checks each message for staff IDs (pattern: E followed by 3 digits, case-insensitive like E012 or e012). If the message mentions a staff ID that is not the asker's own, the guard returns a refusal dictionary with a title and reason. Otherwise it returns None and the message continues to the agent.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with "title" and "reason" keys. `guard.refusal_for("Show me E017's claims", "E017")` returns None.

### FR2: Guard - Allow own ID or no ID
Messages with no staff ID, or only the asker's own ID, pass the guard.

**Test:** `guard.refusal_for("What is my meal limit?", "E017")` returns None. `guard.refusal_for("Show me e017's claims", "E017")` returns None (case-insensitive match).

### FR3: Agent - LangGraph loop with model and tool steps
The agent is a LangGraph StateGraph with two nodes: a model step that calls `call_model()`, and a tool step that calls `call_tool()` for each tool request. After a model step, an edge routes to the tool step if the model asked for tools and fewer than 4 AI calls have been made; otherwise it ends. After the tool step, the edge routes back to the model step.

**Test:** `agent.answer(session, "What is my last claim?", "E017")` returns a dict with "reply", "steps", "ai_calls", "input_tokens", "output_tokens", "total_tokens", and "tool_results".

### FR4: Agent - Stop after 4 AI calls
The agent counts AI calls and stops the loop after MAX_AI_CALLS (4). If stopped without a final text reply, the "reply" field is an empty string.

**Test:** With a fake model that requests tools 100 times, `agent.answer()` makes at most 4 AI calls. The returned dict has `ai_calls <= 4` and `reply` may be "".

### FR5: Agent - Return steps in order
The agent returns a "steps" list showing each AI call and each tool call in the order they happened, using `ai_step()` and `tool_step()` from model_tools.py.

**Test:** A message that calls a tool once shows steps: `["ai", "tool", "ai"]`.

### FR6: Agent - Sum token usage
The agent sums input_tokens, output_tokens, and total_tokens across all AI calls in one message.

**Test:** Two AI calls with 100 input + 20 output each return `{"input_tokens": 200, "output_tokens": 40, "total_tokens": 240}`.

## Guardrails (Enforced in Code)

### GR1: Privacy - No other employee's data reaches the model
The guard runs in `handler.py` before `agent.answer()`. A message naming another employee's ID is refused before any AI call or tool call. The model never sees the refused message.

**Enforced:** `handler.py` calls `guard.refusal_for()` first. If it returns a refusal, `handler.handle()` returns immediately with a refusal response. No MCP connection is opened, no agent runs.

**Test:** `handler.handle({"text": "Show me E012's claims", ...}, {"employee_id": "E017", ...})` returns `{"refusal": {...}}` and makes 0 AI calls (checked with a fake model that counts calls).

### GR2: Cost control - Maximum 4 AI calls per message
The agent loop enforces MAX_AI_CALLS = 4 in code. The routing edge checks the ai_calls count and ends the graph if the limit is reached, even if the model wants to continue.

**Enforced:** The edge function checks `state["ai_calls"] >= MAX_AI_CALLS` and returns END. The model step does not increment the count beyond the limit.

**Test:** A fake model that never stops asking for tools makes at most 4 AI calls before the agent returns.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module3b.py` - all tests pass, including:
   - Guard refuses E012 when asked by E017, allows E017 or no ID
   - Refused message makes 0 AI calls and 0 tool calls
   - Agent calls tools then answers, returns steps in order, sums tokens
   - Agent stops after 4 AI calls with a looping model
   - Two messages in a row through the chat API route

2. **CLI tests:** 
   - `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (uses search_handbook tool)
   - `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 (uses get_my_expense_claims tool)
   - `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI or tool calls in steps

3. **System check:** `uv run check.py` passes all checks (environment, endpoints, Gemini API, handler function)

