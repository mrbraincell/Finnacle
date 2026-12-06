# Requirements - Module 3a: get_my_expense_claims Tool

## Goal

Add a secure MCP tool `get_my_expense_claims` that returns an employee's own expense claims. The tool enforces data privacy by reading who is asking from system metadata, not from AI-generated arguments, so an employee can never see another employee's claims.

## Functional Requirements

### FR1: Return claims for the requesting employee only
The tool returns a JSON list of expense claims belonging to the employee specified in `ctx.request_context.meta.asker_id`. Each claim includes: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033.

### FR2: Sort claims newest first
Claims are sorted by `submitted_on` date in descending order (most recent first).

**Test:** `test_claims_come_newest_first` verifies E012's claims are ordered EXP-0031, EXP-0027.

### FR3: Include all claim fields in documented format
Each claim object contains all 9 CSV columns. Dates appear as YYYY-MM-DD strings. Amounts are numbers representing rupees.

**Test:** `test_each_claim_has_the_described_fields` checks all 8 required fields are present and `expense_date` is "2026-12-07".

### FR4: Accept no inputs from the AI model
The tool function signature accepts zero arguments (except the injected `ctx: Context`). A Pydantic model with no fields enforces this.

**Test:** `test_the_tool_takes_no_inputs` verifies the tool's input schema has no properties.

### FR5: Handle unknown employees gracefully
If the asker_id has no claims in the CSV, return an empty list `[]`.

**Test:** `test_an_unknown_employee_gets_no_claims` verifies E999 receives `[]`.

## Guardrails

### G1: Asker identity comes from system metadata only
The tool reads `asker_id` with `getattr(ctx.request_context.meta, "asker_id", None)`. The AI model never provides the employee ID in the tool's arguments. This prevents prompt injection attacks where a user asks to see another employee's claims.

**Enforcement:** Empty Pydantic input model + reading from `ctx.request_context.meta`.

**Test:** `test_the_tool_takes_no_inputs` confirms no input fields exist.

### G2: Reject calls with no asker
If `asker_id` is `None` (missing from metadata), raise an error with a message containing "asker". This catches integration bugs where the desk fails to pass metadata.

**Enforcement:** Check `asker_id` at the start of the tool function and raise an error if `None`.

**Test:** `test_a_call_with_no_asker_is_refused` verifies the tool returns `isError=True` with "asker" in the message.

### G3: Log to stderr only
The MCP server communicates over stdout. Any print to stdout breaks the JSON protocol. All logging uses the `logger` instance, which FastMCP configures to write to stderr.

**Enforcement:** Use `logger.info()` and `logger.error()` exclusively. Never use `print()`.

**Test:** Visual inspection during test runs (no protocol errors).

### G4: Handle data errors gracefully
If `data/expense_claims.csv` is missing or malformed, log the error to stderr and return an empty list. The desk remains functional even if data is unavailable.

**Enforcement:** Wrap CSV reading in try-except, log the exception, and return `[]`.

**Test:** Manual verification (not in locked tests).

## Tool Description for AI Model

The tool's docstring describes what the AI model needs to know:

```
Get the expense claims of the employee who is asking.

Takes no input. Returns a JSON list of the employee's expense claims, newest first (sorted by submitted_on date descending). Each claim has: claim_id (string, e.g. "EXP-0033"), employee_id (string, e.g. "E017"), expense_date (string in YYYY-MM-DD format), vendor (string), category (string), amount (number in rupees), status (string: "pending", "approved", or "rejected"), decided_by (string, may be empty), submitted_on (string in YYYY-MM-DD format). Returns an empty list if the employee has no claims.
```

## Summary

This tool adds the first private data access to FinnacleDesk. The design prioritizes security: employees cannot access others' claims because the tool reads identity from system-controlled metadata, not from model-generated arguments. The tool follows the existing FastMCP pattern, logs safely to stderr, and handles edge cases gracefully.
