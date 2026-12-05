# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting a rule's text, should we include empty lines before the next heading, or strip all trailing whitespace?

**Options:**
- A) Strip all leading and trailing whitespace from the text
- B) Keep internal paragraph breaks but trim ends
- C) Keep everything exactly as it appears between headings
- D) Other (please describe)

**Recommendation:** A - Use `.strip()` on the extracted text. This keeps the content clean and matches the test's expectation that text should not include the next rule's heading.

**Reasoning:** Clean boundaries make the passages easier to work with and ensure consistent formatting.

[Answer]: AA

---

## Question 2: Score calculation edge cases
If Chroma returns a negative distance (shouldn't happen but could with numerical errors) or a distance > 1, how should we handle the score calculation?

**Options:**
- A) Clamp the score to [0, 1] range: max(0, min(1, 1 - distance))
- B) Trust Chroma's output and don't clamp
- C) Raise an error if distance is outside [0, 1]
- D) Other (please describe)

**Recommendation:** A - Clamp to [0, 1] for safety. Cosine distance should be in [0, 2] theoretically, but clamping the score ensures it's always a valid probability-like value.

**Reasoning:** The requirement says "kept between 0 and 1," which suggests defensive bounds checking.

[Answer]: AA

---

## Question 3: found_rule_ids() duplicate handling
If the reply mentions the same rule ID multiple times (e.g., "FIN-001 says X. Also FIN-001 covers Y"), should we return it once or multiple times?

**Options:**
- A) Return each ID only once, in order of first mention
- B) Return each ID every time it appears
- C) Return unique IDs in alphabetical order
- D) Other (please describe)

**Recommendation:** A - Each ID appears once, in the order the reply first mentions it. This matches the requirement "in the order the reply first names them."

**Reasoning:** Duplicate citations would clutter the UI, and "first names them" implies tracking first occurrence.

[Answer]: AA

---

## Question 4: Rule ID extraction from reply
Should we match rule IDs case-insensitively (fin-001, FIN-001, Fin-001) or only exact uppercase matches?

**Options:**
- A) Case-insensitive matching (fin-001 matches FIN-001)
- B) Exact uppercase only (FIN-001)
- C) Match both formats but normalize to uppercase
- D) Other (please describe)

**Recommendation:** B - Exact uppercase only. The handbook uses uppercase (FIN-001), the pattern expects uppercase, and Gemini is instructed to cite uppercase IDs.

**Reasoning:** The regex pattern `\b[A-Z]+-\d{3}\b` only matches uppercase. Keep it simple and consistent.

[Answer]: BB

---

## Question 5: Chroma query parameters
When calling `collection.query()`, should we specify any additional parameters beyond `query_embeddings` and `n_results`?

**Options:**
- A) Use only query_embeddings and n_results=TOP_K
- B) Add include=["metadatas", "documents", "distances"]
- C) Add where filters for specific rule types
- D) Other (please describe)

**Recommendation:** B - Explicitly request metadatas, documents, and distances. This ensures we get all the data we need for building the response.

**Reasoning:** ChromaDB's default includes might not return everything we need. Being explicit avoids surprises.

[Answer]: BB

---

## Question 6: Empty search results
If the handbook index is empty or the search returns no results, what should `search()` return?

**Options:**
- A) Return an empty list []
- B) Raise an exception
- C) Return a list with a default "no results" passage
- D) Other (please describe)

**Recommendation:** A - Return an empty list. The handler already checks for empty passages and falls back to asking Gemini without handbook context.

**Reasoning:** Empty list is the simplest API, and the handler is already designed to handle it gracefully.

[Answer]: AA

---

## Assumptions
1. The handbook has exactly 12 rules (FIN-001 through FIN-011, plus one more rule)
2. Rule headings always follow the pattern `### **RULE-ID Title**` exactly
3. Chroma returns distances in ascending order (closest first)
4. The `embed_question()` function always returns a valid embedding vector
5. Rule IDs in the reply will always be uppercase (Gemini is instructed to do so)
6. The passages list passed to `found_rule_ids()` is always the same list returned by `search()`
7. No rule text contains another rule's heading in its body (only as actual section headers)
8. Chroma's cosine distance will be in [0, 2] range for normalized vectors
