# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py`
**What changes:** Fill the body of `split_into_rules(text)` function (lines after the docstring).

**What stays the same:**
- All imports and constants (RULE_ID_PATTERN, HANDBOOK_URL, etc.)
- `download_handbook()` function
- `clean_markdown()` function
- `embed_passages()` function (embedding logic)
- `build_index()` function (ChromaDB storage)
- `main()` function

**What we add:**
- Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
- For each match, extract rule_id (group 1) and title (group 2)
- Slice text from end of this heading to start of next heading (or end of file)
- Strip whitespace from the text
- Build full_content as f"{rule_id} {title}\n\n{text}"
- Return list of dicts with rule_id, title, text, full_content

### 2. `handbook_search.py`
**What changes:** Fill the bodies of `search(question)` and `found_rule_ids(reply, passages)` functions.

**What stays the same:**
- All imports and constants (TOP_K, RULE_ID pattern, paths)
- `_fix_windows_stream_limit()` helper
- `open_collection()` function
- `embed_question()` function

**What we add for search():**
- Call `embed_question(question)` to get the query vector
- Call `open_collection()` to get the ChromaDB collection
- Call `collection.query(query_embeddings=[embedding], n_results=TOP_K, include=["metadatas", "documents", "distances"])`
- For each result, extract metadata and calculate score = max(0, min(1, 1 - distance))
- Build list of passage dicts with rule_id, title, text, source, score
- Return the list (already sorted best-first by Chroma)

**What we add for found_rule_ids():**
- Use `RULE_ID.findall(reply)` to extract all rule IDs from reply text
- Build a set of valid IDs from passages: `{p["rule_id"] for p in passages}`
- For each ID found in reply (maintaining order), check if it's in the valid set
- Keep only the first occurrence of each ID (deduplicate)
- Return list of verified IDs

### 3. No other files change
The execution plan checklist requires that `handler.py`, `main.py`, `ui/`, the given helpers in both modified files, and `tests/test_module2.py` remain unchanged.

## Tests to Write

No new test files needed. The existing `tests/test_module2.py` has 7 tests covering all requirements:
1. Splits handbook into 12 rules
2. Each rule has correct id, title, and text boundaries
3. Closest rule comes first in search results
4. Passages have all required fields and are sorted by score
5. Only rule IDs the search found are kept
6. Made-up rules don't appear as sources (full integration test)
7. Live test: meal question finds FIN-001 (skipped by default)

If we want additional tests (like testing empty search results or multiple mentions of same ID), we would create `tests/test_module2_extra.py`, but this is optional.

## Tests to Run

After implementing the code:

1. **Unit tests:** `uv run pytest tests/test_module2.py`
   - Expected: 6 passed, 1 skipped (the live test)

2. **Build index:** `uv run build_index.py`
   - Expected: Output ends with "Rules indexed: 12"

3. **CLI test - real citation:** `uv run ask.py "What is my meal limit?" --as E012`
   - Expected: Reply mentions FIN-001, citations list includes FIN-001

4. **CLI test - hallucinated citation:** `uv run ask.py "What does rule FIN-099 say?" --as E012`
   - Expected: Reply acknowledges FIN-099 doesn't exist, no citations shown

5. **System check:** `uv run check.py`
   - Expected: All checks PASS

## What We Will Not Do

- Not modifying the download, cleaning, embedding, or ChromaDB storage logic
- Not changing `handler.py` or how it uses the search results
- Not modifying the given helper functions
- Not changing library versions (chromadb stays at 1.5.9)
- Not adding features beyond the three functions (no reranking, no filtering by rule type, no hybrid search)
- Not implementing custom similarity metrics (we use Chroma's cosine distance)
- Not adding caching or optimization (straightforward implementation first)

## Implementation Order

1. **Implement `split_into_rules()`** - Parse handbook into 12 rules
   - Test with: rule count check, FIN-001 content check

2. **Implement `search()`** - Semantic search with scores
   - Test with: fake index tests (closest rule, score calculation)

3. **Implement `found_rule_ids()`** - Citation filtering
   - Test with: rule ID extraction and filtering tests

4. **Build the index** - Run build_index.py with real embedding
   - Verify: 12 rules indexed

5. **Test with CLI** - Real questions with real Gemini
   - Verify: Correct citations, no hallucinations

6. **Run full system check**
   - Verify: All integration points work

## Dependencies Between Functions

- `split_into_rules()` must work before we can build the index
- The index must exist before `search()` can be tested with real data
- `found_rule_ids()` is independent (pure Python, no external dependencies)
- Handler uses both `search()` and `found_rule_ids()` together

We can implement and test `found_rule_ids()` immediately with fake data. `split_into_rules()` and `search()` should be implemented in that order since the index needs parsed rules.
