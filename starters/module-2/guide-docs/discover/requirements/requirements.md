# Requirements - Module 2: RAG over the Finance Handbook

## Goal
Implement three functions to enable Retrieval-Augmented Generation (RAG) for FinnacleDesk. The desk will answer finance questions by finding relevant handbook rules, giving them to Gemini as context, and showing only verified sources. This ensures every answer can be traced back to official policy, and prevents hallucinated rule citations from appearing.

## Functional Requirements

### FR1: Parse handbook into individual rule passages
**Function:** `split_into_rules(text)` in `build_index.py`

Extract each rule from the cleaned handbook text using the given `RULE_ID_PATTERN` regex: `### \*\*([A-Z]+-\d{3}) (.+?)\*\*`

For each match:
- Group 1 is the `rule_id` (e.g., "FIN-001")
- Group 2 is the `title` (e.g., "Meals")
- The `text` runs from the end of this heading to the start of the next heading (or end of file), with all leading/trailing whitespace stripped
- The `full_content` is formatted as: `"{rule_id} {title}\n\n{text}"` (this is what gets embedded)

Return a list of dicts in handbook order, each with: `rule_id`, `title`, `text`, `full_content`.

**Test:** `test_the_handbook_splits_into_its_12_rules` verifies 12 rules are extracted with valid IDs. `test_each_rule_has_its_id_title_and_text` checks FIN-001 has "Meals" title, contains "2,500", and doesn't include FIN-003 text.

**Why it matters:** Each rule becomes a separate passage in the vector database. When someone asks "What is my meal limit?", the search can find just the Meals rule, not the entire handbook.

### FR2: Find the most relevant handbook passages for a question
**Function:** `search(question)` in `handbook_search.py`

Convert the question to a vector using the given `embed_question()` function, open the ChromaDB collection with `open_collection()`, and query for the TOP_K (5) most similar passages.

For each passage returned by ChromaDB:
- Extract metadata fields: `rule_id`, `title`, `text`, `source`
- Calculate `score` as: `max(0, min(1, 1 - distance))` where distance is Chroma's cosine distance
- Build a dict with these 5 fields

Return a list of passage dicts, best match first (highest score first).

**Test:** `test_the_closest_rule_comes_first` uses a fake index where FIN-003's vector is [0, 1, 0] and the question embeds to [0.05, 1.0, 0]. FIN-003 should be first with score > 0.99. `test_passages_are_best_first_with_all_their_fields` checks scores are descending, in [0, 1], and all fields are present.

**Why it matters:** This is semantic search - it finds rules by meaning, not keywords. "What can I spend on lunch?" matches FIN-001 Meals even though it doesn't use the word "meal". The score tells us confidence (0.9+ is very relevant, 0.5 is weak).

### FR3: Filter rule IDs to prevent hallucinated citations
**Function:** `found_rule_ids(reply, passages)` in `handbook_search.py`

Extract all rule IDs from the reply text using the regex pattern `\b[A-Z]+-\d{3}\b` (matches uppercase IDs like FIN-001).

For each ID found in the reply, in the order they first appear:
- Check if this ID exists in any passage's `rule_id` field
- If yes, add it to the result list (only once per ID)
- If no (e.g., FIN-099 was made up), skip it entirely

Return a list of verified rule IDs, in the order the reply first mentions them, with no duplicates.

**Test:** `test_only_rule_ids_the_search_found_are_kept` gives passages [FIN-001, FIN-003] and reply "Per FIN-099 and FIN-001, meals are covered (FIN-001)." Result should be ["FIN-001"] only. `test_a_made_up_rule_is_never_shown_as_a_source` runs the full handler with a reply mentioning FIN-099, verifying citations only include FIN-001.

**Why it matters:** Large language models sometimes "hallucinate" - they might invent rule FIN-099 that doesn't exist. Finance teams need to trust citations, so we only show sources the search actually found.

## Guardrails

### G1: Rule text boundaries must be exact
A rule's text must stop at the next rule's heading, not include it. If FIN-001 Meals ends and FIN-003 Submission deadline begins, FIN-001's text must not contain "FIN-003".

**Enforcement:** Use regex to find heading positions, then slice text between them. Strip whitespace from extracted text.

**Verification:** Test `test_each_rule_has_its_id_title_and_text` explicitly checks `"FIN-003" not in meals["text"]`.

### G2: Scores must stay in valid probability range [0, 1]
ChromaDB cosine distances are typically [0, 2], but numerical errors could produce invalid values. Scores must be clamped.

**Enforcement:** Use `max(0, min(1, 1 - distance))` formula to ensure the score is always between 0 and 1.

**Verification:** Test `test_passages_are_best_first_with_all_their_fields` checks `all(0.0 <= s <= 1.0 for s in scores)`.

### G3: Never show citations for IDs not in the search results
Only rule IDs that appear in the passages list can be returned by `found_rule_ids()`. Made-up IDs like FIN-099 must be filtered out.

**Enforcement:** Build a set of valid IDs from passages, then check each extracted ID against this set.

**Verification:** Test `test_a_made_up_rule_is_never_shown_as_a_source` specifically tests that FIN-099 (hallucinated) is not in citations.

### G4: Don't modify given code
The download, cleaning, embedding, and storage in `build_index.py` are locked. `open_collection()` and `embed_question()` in `handbook_search.py` are given. `handler.py`, `main.py`, `ui/`, and tests are locked.

**Enforcement:** Only edit the three specified functions: `split_into_rules()`, `search()`, and `found_rule_ids()`.

**Verification:** Execution plan checklist confirms only these functions change.

## Testing Strategy

**Unit tests (fake index):** `tests/test_module2.py` uses:
- Saved handbook file (no download needed)
- Fake embedder that returns fixed vectors
- Ephemeral ChromaDB collection (throwaway, no persistence)
- Tests cover: parsing 12 rules, semantic search with scores, citation filtering

**Live test (real index):** `test_live_the_meal_question_finds_fin_001` queries the real index with a real question when `RUN_LIVE=1`.

**Integration tests via CLI:**
- `uv run build_index.py` - should end with "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001 only
- `uv run ask.py "What does rule FIN-099 say?" --as E012` - should show no citation for FIN-099

**System check:** `uv run check.py` runs all checks including RAG functionality.

## How RAG Works (for learning)

Traditional chatbots answer from their training data (memory). They might give outdated answers or make up facts. **RAG (Retrieval-Augmented Generation)** solves this:

1. **Retrieval:** Find relevant documents from a knowledge base (handbook)
2. **Augmentation:** Add those documents to the prompt as context
3. **Generation:** Let the LLM answer based on the provided context

**The vector database (ChromaDB):**
- Each rule is converted to a vector (list of numbers) that represents its meaning
- Vectors for similar text are close together in multi-dimensional space
- When you ask "What's my meal limit?", your question becomes a vector
- ChromaDB finds the closest rule vectors using cosine similarity
- These are the most relevant rules, even if they don't share exact keywords

**Why cosine distance:**
- Measures the angle between two vectors (0° = same direction, 180° = opposite)
- Distance 0 = identical meaning, distance 1 = perpendicular (unrelated), distance 2 = opposite
- Score = 1 - distance, so score 1.0 = perfect match, score 0.5 = somewhat related, score 0.0 = unrelated

## Success Criteria
1. All unit tests pass: `uv run pytest tests/test_module2.py` shows "passed" (live test skipped)
2. Index builds successfully: `uv run build_index.py` shows "Rules indexed: 12"
3. Real question finds correct rule: `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
4. Hallucinated rule is filtered: `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. All system checks pass: `uv run check.py` shows all PASS
