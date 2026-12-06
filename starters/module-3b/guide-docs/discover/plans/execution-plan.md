# Execution Plan - Module 3b: Guard and Agent

## Files to Change

### 1. `guard.py` - Add the guard function
**What:** Implement `refusal_for(text, asker_id)` to detect and refuse messages about other employees' data.

**How:** Use a regex pattern `r'\bE\d{3}\b'` (case-insensitive) to find all staff IDs in the message text. If any ID doesn't match the asker's ID, return `{"title": "...", "reason": "..."}`. Otherwise return None.

**Why this order:** The guard is simpler than the agent and has no dependencies. Building it first lets us test the privacy guardrail immediately.

### 2. `agent.py` - Add the agent loop
**What:** Implement `answer(session, text, asker_id)` as a LangGraph StateGraph with model and tool steps.

**How:** 
- Define a state TypedDict with: conversation (list), ai_calls (int), steps (list), tool_results (list), reply (str), input_tokens, output_tokens, total_tokens (all int)
- Create two node functions: `model_step(state)` calls `call_model()` and updates state; `tool_step(state)` calls `call_tool()` for each requested tool
- Create a routing edge function: after model_step, go to tool_step if tools were requested and ai_calls < MAX_AI_CALLS, otherwise END
- Return the final state's reply, steps, tokens, and tool_results

**Why this order:** After the guard works, the agent completes the module. The agent depends on understanding LangGraph's state management, which is the core learning goal.

## Tests to Write

No new test files needed. The locked test file `tests/test_module3b.py` already covers:
- Guard refuses other IDs, allows own ID
- Refused messages make 0 AI calls
- Agent calls tools and answers
- Agent returns steps in order
- Agent sums tokens correctly
- Agent stops after 4 AI calls
- Two messages through the chat route

## What We Will NOT Do

Following the module scope:

- **No conversation memory:** Each message is independent. History is not passed to the model (Module 3a behavior).
- **No questions back to the user:** The agent answers from tools or says "contact Finance team" (handled in handler.py).
- **No YAML allow-list:** All tool calls are allowed. Filtering by tool name is in the full build only.
- **No new tools:** We use the existing `search_handbook` and `get_my_expense_claims` from earlier modules.
- **No changes to given files:** `handler.py`, `model_tools.py`, `mcp_runtime.py`, and the locked test stay as-is.

## Summary

Two files change, in order: `guard.py` (simple regex check), then `agent.py` (LangGraph loop). The existing test suite validates both. This is one deliverable: the guard and agent working together as privacy and cost guardrails.

