# Test Report - Module 2

## Unit Tests with Fake Index

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:**
```
==================================== test session starts =====================================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\viraj\Workspace\FinnacleDesk-Student-Pack\starters\module-2
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                                            collected 7 items                                                                             
tests\test_module2.py ......s                                                           [100%]
================================ 6 passed, 1 skipped in 2.35s ================================
```

**Status:** ✅ PASS - All 6 tests pass, 1 live test skipped (as expected)

**Tests verified:**
- ✅ Handbook splits into 12 rules with valid IDs
- ✅ Each rule has correct id, title, and text (FIN-001 Meals contains "2,500", doesn't include FIN-003)
- ✅ Closest rule comes first in search results (FIN-003 with score > 0.99)
- ✅ Passages have all fields and are sorted by score descending
- ✅ Only rule IDs the search found are kept (FIN-099 filtered out)
- ✅ Made-up rules don't appear as sources (full integration test)

## Rule Parsing Verification

**Command:** Python script to parse handbook and count rules

**Result:**
```
Rules found: 12
Rule IDs: ['FIN-001', 'FIN-003', 'FIN-004', 'FIN-005', 'FIN-006', 'FIN-007', 'FIN-008', 'FIN-009', 'FIN-010', 'FIN-011', 'FIN-014', 'AUTO-001']
```

**Status:** ✅ PASS - Exactly 12 rules parsed correctly

## Index Building

**Command:** `uv run python build_index.py`

**Current behavior:** Handbook downloads successfully, splits into 12 rules, but requires GEMINI_API_KEY in .env to generate embeddings.

**Status:** ⏸️ WAITING - Student needs to copy `.env.example` to `.env` and add their GEMINI_API_KEY

## CLI Integration Tests

**Status:** ⏸️ WAITING - Needs index to be built first

## System Check

**Status:** ⏸️ WAITING - Needs index and .env setup

## Implementation Verification

### split_into_rules() - build_index.py
- ✅ Uses `RULE_ID_PATTERN.finditer()` to find all headings
- ✅ Extracts rule_id from group(1) and title from group(2)
- ✅ Determines text boundaries: from match.end() to next match.start()
- ✅ Strips whitespace with `.strip()`
- ✅ Builds full_content as f"{rule_id} {title}\n\n{text}"
- ✅ Returns list of dicts with rule_id, title, text, full_content

### search() - handbook_search.py
- ✅ Calls `embed_question(question)` to get query vector
- ✅ Calls `open_collection()` to get ChromaDB collection
- ✅ Queries with `query_embeddings=[embedding], n_results=TOP_K, include=["metadatas", "documents", "distances"]`
- ✅ Extracts nested results with index [0]
- ✅ Calculates score with `max(0.0, min(1.0, 1.0 - distance))`
- ✅ Returns passages with rule_id, title, text, source, score

### found_rule_ids() - handbook_search.py
- ✅ Uses `RULE_ID.findall(reply)` to extract all IDs from reply
- ✅ Builds `valid_ids` set from passages
- ✅ Filters IDs: only keeps those in valid_ids
- ✅ Deduplicates: tracks seen IDs, only includes first occurrence
- ✅ Maintains order: returns IDs in order they appear in reply

## Next Steps

**For the student:**
1. Create `.env` file from `.env.example`:
   ```powershell
   Copy-Item .env.example .env
   ```

2. Add your GEMINI_API_KEY to `.env` (get from https://aistudio.google.com/app/apikey)

3. Build the index:
   ```powershell
   uv run python build_index.py
   ```
   - Should end with "Rules indexed: 12"

4. Test with CLI:
   ```powershell
   uv run python ask.py "What is my meal limit?" --as E012
   ```
   - Should cite FIN-001

5. Test hallucination filtering:
   ```powershell
   uv run python ask.py "What does rule FIN-099 say?" --as E012
   ```
   - Should show no citation for FIN-099

6. Run system check:
   ```powershell
   uv run python check.py
   ```
   - Should show all PASS
