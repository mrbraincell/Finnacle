# Requirement Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
When checking for another employee's ID in the guard, should we match only the exact pattern `E\d{3}` (like E012, e012), or should we also catch variations like `E-012`, `E 012`, or partial numbers?

**Options:**
- A. Match only `E\d{3}` (case-insensitive) - simple and clear
- B. Match variations with spaces/hyphens too - more defensive
- C. Match any E followed by digits - catches E1, E99999 too
- D. Other (please describe)

**Recommended:** A
**Reason:** The tests show E012 and e012 specifically. Keep it simple and match what employees actually use.

[Answer]: A

---

## Question 2: LangGraph state structure
What fields should the agent's state TypedDict include? The agent needs to track the conversation, steps, tokens, and tool results.

**Options:**
- A. Minimal: conversation, ai_calls, steps, tool_results, reply, tokens (input/output/total)
- B. Add a "done" flag to control termination
- C. Add individual tool tracking fields for each tool type
- D. Other (please describe)

**Recommended:** A
**Reason:** The tests expect specific return fields (reply, steps, ai_calls, tokens, tool_results). Keep state matching the required output.

[Answer]: A

---

## Question 3: Edge routing logic
After a model step, the edge must decide: continue to tools, or end? When should it end?

**Options:**
- A. End if: (no tool calls) OR (ai_calls >= MAX_AI_CALLS)
- B. End only if no tool calls (let the model step enforce the limit)
- C. End if: (no tool calls) OR (ai_calls >= MAX_AI_CALLS) OR (got a text reply)
- D. Other (please describe)

**Recommended:** A
**Reason:** The model step can still return a reply after hitting the limit, but the edge must stop the loop from continuing. Option A is clear and testable.

[Answer]: A

---

## Question 4: Tool call error handling
If a tool call fails (raises an exception), should the agent continue with the error as a message to the model, or stop immediately?

**Options:**
- A. Continue: pass the error to the model in tool_reply() so it can try another approach
- B. Stop: return immediately with an error step
- C. Continue for some errors, stop for others (e.g., MCP connection failures)
- D. Other (please describe)

**Recommended:** A
**Reason:** The model might recover by trying a different tool or approach. `model_tools.py` already wraps results as `{"error": ...}` for the model.

[Answer]: A

---

## Question 5: Return value when hitting MAX_AI_CALLS
If the agent stops at the 4-call limit without getting a final text reply, what should it return as `reply`?

**Options:**
- A. Empty string "" - the tests check this case
- B. A fallback message like "I ran out of thinking steps"
- C. The last model response text, even if it's a tool request
- D. Other (please describe)

**Recommended:** A
**Reason:** The test says `assert result["reply"] == "Your last claim, EXP-0033, is pending."` for the normal case but expects an empty reply when stopped early. Keep it simple.

[Answer]: A

---

## Question 6: Conversation history initialization
Should the agent start with just the user's message, or include system context?

**Options:**
- A. Just the user's message: `[types.Content(role="user", parts=[types.Part(text=text)])]`
- B. Add system message first with FinnacleDesk identity
- C. The docstring says start with the user's message, follow that
- D. Other (please describe)

**Recommended:** C (same as A)
**Reason:** The docstring explicitly says "Start the conversation with the employee's message". The system instruction is already in `call_model()`.

[Answer]: C

---

## Assumptions
1. The MCP server and tools (`search_handbook`, `get_my_expense_claims`) are already working from Module 2 and 3a.
2. The guard runs before the agent (enforced in `handler.py`), so the agent never sees refused messages.
3. LangGraph 1.2.16 is the correct version and supports the `StateGraph` API we'll use.
4. The employee's message contains only text; no image or file handling is needed in this module.
5. Each message gets a fresh MCP connection (handled by `mcp_runtime.py`), so the agent doesn't manage connections.
6. Token counting adds up across all AI calls in one message turn.

