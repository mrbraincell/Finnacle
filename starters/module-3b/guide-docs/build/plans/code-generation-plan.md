# Code Generation Plan - Module 3b: Guard and Agent

## Part 1: The Guard (`guard.py`)

- [x] Import `re` module for regex pattern matching
- [x] Define the staff ID pattern: `r'\bE\d{3}\b'` with case-insensitive flag
- [x] In `refusal_for(text, asker_id)`:
  - [x] Find all staff IDs in the message text using `re.findall()`
  - [x] Convert asker_id to uppercase for comparison
  - [x] Check if any found ID doesn't match the asker's ID (case-insensitive)
  - [x] If other employee's ID found: return `{"title": "Access Denied", "reason": "You can only view your own expense claims and information."}`
  - [x] Otherwise: return `None`
- [x] Test manually: `python -c "import guard; print(guard.refusal_for('Show me E012', 'E017'))"` should return a dict

## Part 2: The Agent (`agent.py`)

### Step 2.1: Imports and State Definition
- [x] Import required modules: `google.genai.types`, `mcp.ClientSession`, `langgraph` (StateGraph, START, END), `typing_extensions.TypedDict`
- [x] Import from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define `AgentState` TypedDict with fields:
  - [x] `conversation`: list of types.Content
  - [x] `ai_calls`: int
  - [x] `steps`: list of dicts
  - [x] `tool_results`: list of dicts with "name" and "data"
  - [x] `reply`: str
  - [x] `input_tokens`: int
  - [x] `output_tokens`: int
  - [x] `total_tokens`: int

### Step 2.2: Model Step Node
- [x] Define `async def run_model(state: AgentState) -> AgentState:`
  - [x] Get the tools list: `tools = await list_tools(state["session"])`
  - [x] Call the model: `result = await call_model(state["conversation"], tools)`
  - [x] Increment `ai_calls` by 1
  - [x] Append the model's Content to `conversation`
  - [x] Add the AI step to `steps` using `ai_step(ai_calls, result)`
  - [x] Update token counts (add result's tokens to running totals)
  - [x] Update `reply` with result's text (may be empty if only tool calls)
  - [x] Store tool calls in state temporarily (for tool_step to use)
  - [x] Return updated state

### Step 2.3: Tool Step Node
- [x] Define `async def run_tools(state: AgentState) -> AgentState:`
  - [x] Get the tool calls from state (stored by model_step)
  - [x] For each tool call:
    - [x] Call `call_tool(session, call.name, call.args, asker_id)` with error handling
    - [x] Track the result (or exception) with timing
    - [x] Add tool step to `steps` using `tool_step(name, result, seconds)`
    - [x] Add to `tool_results` list as `{"name": name, "data": result}`
  - [x] Build the tool reply message using `tool_reply(calls_and_results)`
  - [x] Append the tool reply to `conversation`
  - [x] Return updated state

### Step 2.4: Routing Edge
- [x] Define `def should_continue(state: AgentState) -> str:`
  - [x] If `ai_calls >= MAX_AI_CALLS`: return END
  - [x] If no tool calls were made (check last model result): return END
  - [x] Otherwise: return "tools" (the name of the run_tools node)

### Step 2.5: Graph Construction and Execution
- [x] In `async def answer(session, text, asker_id) -> dict:`:
  - [x] Initialize state with:
    - [x] `conversation`: `[types.Content(role="user", parts=[types.Part(text=text)])]`
    - [x] `ai_calls`: 0
    - [x] `steps`: []
    - [x] `tool_results`: []
    - [x] `reply`: ""
    - [x] `input_tokens`, `output_tokens`, `total_tokens`: all 0
    - [x] `session`: session (store in state so nodes can access it)
    - [x] `asker_id`: asker_id (store in state for tool calls)
  - [x] Create the StateGraph: `graph = StateGraph(AgentState)`
  - [x] Add nodes: `graph.add_node("model", run_model)` and `graph.add_node("tools", run_tools)`
  - [x] Add edges:
    - [x] From START to "model"
    - [x] From "model" to should_continue (conditional edge)
    - [x] From "tools" to "model"
  - [x] Compile the graph: `app = graph.compile()`
  - [x] Run the graph: `final_state = await app.ainvoke(state)`
  - [x] Return dict with: `reply`, `steps`, `ai_calls`, token counts, `tool_results`

## Verification After Each Part

- [x] After Part 1: Run `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id -v`
- [x] After Part 1: Run `uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own -v`
- [x] After Part 2: Run `uv run pytest tests/test_module3b.py -v` (all tests)
- [ ] After Part 2: Run `uv run ask.py "What is my meal limit?" --as E012` (requires .env setup)
- [ ] After Part 2: Run `uv run check.py` (requires .env setup)

