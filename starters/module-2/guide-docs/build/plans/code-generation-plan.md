# Code Generation Plan - Module 2

## Function 1: split_into_rules() in build_index.py

### Step 1: Find all rule headings with regex
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all matches
- [x] Store matches in a list to access their positions

**Why:** `finditer()` gives us match objects with `.start()` and `.end()` positions, plus the captured groups (rule_id and title). We need positions to know where each rule's text begins and ends.

### Step 2: Extract rule_id and title from each match
- [x] For each match, get `rule_id = match.group(1)` (e.g., "FIN-001")
- [x] Get `title = match.group(2)` (e.g., "Meals")

**Why:** The regex pattern `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` captures two groups: group 1 is the ID, group 2 is the title. These become fields in our result dict.

### Step 3: Determine text boundaries for each rule
- [x] For each rule at index i, the text starts at `match.end()` (after the heading)
- [x] The text ends at the start of the next heading: `matches[i+1].start()` if there is a next match, otherwise end of file
- [x] Slice the text: `text[start_pos:end_pos]`

**Why:** A rule's text is everything between its heading and the next heading. This ensures FIN-001's text doesn't include FIN-003's heading or content.

### Step 4: Clean the extracted text
- [x] Call `.strip()` on the extracted text to remove leading/trailing whitespace

**Why:** Markdown might have blank lines before the next heading. Stripping gives clean text without extra newlines at the ends.

### Step 5: Build full_content for embedding
- [x] Format as: `full_content = f"{rule_id} {title}\n\n{text}"`

**Why:** When we embed this text, we want the vector to capture the rule ID and title too, not just the body. This helps search match on both "FIN-001" and "Meals" keywords plus the content.

### Step 6: Build result dict for each rule
- [x] Create dict with keys: `rule_id`, `title`, `text`, `full_content`
- [x] Append to results list

**Why:** This is the structure the rest of the code expects: `embed_passages()` will read `full_content`, and ChromaDB will store the metadata fields.

### Step 7: Return the list of rule dicts
- [x] Return the complete list (should have 12 rules for the handbook)

**Why:** The caller needs all rules to embed and index them.

## Function 2: search() in handbook_search.py

### Step 8: Embed the question into a vector
- [x] Call `embedding = embed_question(question)`

**Why:** To search by similarity, the question needs to be in the same vector space as the rule passages. The same embedding model (gemini-embedding-2) is used for both, with task type RETRIEVAL_QUERY for questions.

### Step 9: Open the ChromaDB collection
- [x] Call `collection = open_collection()`

**Why:** This gets us the ChromaDB collection that build_index.py filled with rule embeddings. It handles the Windows stream limit fix and loads the persistent collection.

### Step 10: Query ChromaDB for similar passages
- [x] Call `results = collection.query(query_embeddings=[embedding], n_results=TOP_K, include=["metadatas", "documents", "distances"])`

**Why:** 
- `query_embeddings=[embedding]` - We pass our question vector in a list (Chroma expects a list of embeddings)
- `n_results=TOP_K` - Get the 5 closest matches
- `include=[...]` - Explicitly request metadatas (rule_id, title, etc.), documents (full_content), and distances (for score calculation)

### Step 11: Extract results from ChromaDB response
- [x] Get lists: `ids = results['ids'][0]`, `metadatas = results['metadatas'][0]`, `distances = results['distances'][0]`

**Why:** ChromaDB returns nested lists (outer list is for batch queries, inner list is for results). We only sent one query, so we take index [0] to get the actual results list.

### Step 12: Build passage dicts with scores
- [x] Loop through results using `zip(metadatas, distances)`
- [x] For each passage, calculate `score = max(0, min(1, 1 - distance))`
- [x] Extract fields from metadata: `rule_id`, `title`, `text`, `source`
- [x] Build dict with these 5 fields: `rule_id`, `title`, `text`, `source`, `score`
- [x] Append to passages list

**Why:**
- ChromaDB returns cosine distance (0 = identical, 1 = perpendicular, 2 = opposite)
- Score = 1 - distance flips it (1 = identical, 0 = unrelated)
- Clamping with max(0, min(1, ...)) ensures score stays in [0, 1] even if distance is slightly outside [0, 1] due to numerical errors
- Metadata contains all the rule information we stored during indexing

### Step 13: Return the passages list
- [x] Return the list (already sorted best-first by ChromaDB)

**Why:** ChromaDB returns results sorted by distance (ascending), which means sorted by score (descending). No need to re-sort.

## Function 3: found_rule_ids() in handbook_search.py

### Step 14: Extract all rule IDs from the reply
- [x] Use `RULE_ID.findall(reply)` to find all matches of pattern `\b[A-Z]+-\d{3}\b`

**Why:** Gemini's reply might say "According to FIN-001, meals are covered. See also FIN-003 and AUTO-001." We need to extract all these IDs to check which ones are real.

### Step 15: Build set of valid rule IDs from passages
- [x] Create: `valid_ids = {p["rule_id"] for p in passages}`

**Why:** A set gives O(1) lookup time for checking if an ID exists. These are the only IDs the search actually found, so only these can be shown as sources.

### Step 16: Filter and deduplicate rule IDs
- [x] Create empty result list and a set to track seen IDs
- [x] For each ID in the reply (in order found):
  - Check if ID is in `valid_ids` AND not already in seen set
  - If yes, add to result list and mark as seen
  - If no, skip it

**Why:**
- Only keep IDs that the search found (prevents hallucinations like FIN-099)
- Deduplicate: if reply mentions "FIN-001" three times, only include it once
- Maintain order: citations appear in the order the reply first mentions them

### Step 17: Return the filtered list
- [x] Return the list of verified rule IDs

**Why:** Handler will use this list to build the citations shown to the user. Only verified sources appear.

## Implementation Notes

**For split_into_rules():**
- The regex pattern is already defined: `RULE_ID_PATTERN = re.compile(r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*', re.MULTILINE)`
- Use `.finditer()` not `.findall()` because we need positions
- Last rule's text goes to end of file: use `len(text)` as the end position

**For search():**
- ChromaDB returns results as nested lists: `{'ids': [[...]], 'metadatas': [[...]], 'distances': [[...]]}`
- Take index [0] from each to get the actual result lists
- If collection is empty or no results found, ChromaDB returns empty lists (handle gracefully by returning [])

**For found_rule_ids():**
- Use `RULE_ID` constant (already defined in handbook_search.py): `re.compile(r"\b[A-Z]+-\d{3}\b")`
- Word boundaries `\b` ensure we match "FIN-001" but not "AFIN-001" or "FIN-0011"
- Order matters: use a list for results, not a set
- Empty passages list means no valid IDs, so result will be empty list []
