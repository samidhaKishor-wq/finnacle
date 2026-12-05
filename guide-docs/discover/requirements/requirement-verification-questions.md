# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When parsing the handbook, each rule's text runs from the end of its heading line to the start of the next heading. Should the rule's text include:
- The blank line(s) immediately after the heading?
- Any trailing blank lines before the next heading?

**Options:**
- A. Strip all leading and trailing whitespace from each rule's text (clean boundaries)
- B. Keep one blank line at the start for readability
- C. Keep all whitespace exactly as it appears in the handbook
- D. Other (please describe)

**Recommended:** A - Strip all leading and trailing whitespace for clean, consistent passages.

**Reasoning:** Clean text makes embeddings more focused on content rather than formatting, and matches standard text processing practices.

[Answer]: A

---

## Question 2: Score range handling
The score is defined as `1 - cosine_distance`. ChromaDB can return negative distances in edge cases. Should the score:
- Be clamped to [0, 1]?
- Allow negative values if they occur?

**Options:**
- A. Clamp to [0, 1] using `max(0, min(1, 1 - distance))`
- B. Simple `1 - distance` with no bounds checking
- C. Clamp only the lower bound to 0
- D. Other (please describe)

**Recommended:** A - Clamp to [0, 1] to guarantee the documented range.

**Reasoning:** The requirement says "score from 0 to 1", so we should enforce that range even if unusual distance values occur.

[Answer]: A

---

## Question 3: Rule ID extraction order
When extracting rule IDs from the reply, if a rule ID appears multiple times (e.g., "FIN-001 covers meals. See FIN-001 for limits."), should we:
- Include it only once at its first mention?
- Include it multiple times?

**Options:**
- A. Each ID appears once, at its first position in the reply
- B. Include every occurrence (duplicates allowed)
- C. Include once, but at the last position
- D. Other (please describe)

**Recommended:** A - Each ID once, at first mention, preserving the order the reply introduces them.

**Reasoning:** The requirement says "in the order the reply first names them", which implies uniqueness and first-occurrence ordering.

[Answer]: A

---

## Question 4: Case sensitivity for rule IDs
The pattern `\b[A-Z]+-\d{3}\b` matches uppercase rule IDs. If Gemini's reply contains a lowercase or mixed-case ID like "fin-001" or "Fin-001", should we:
- Match case-insensitively and normalize to uppercase?
- Match only exact uppercase IDs?

**Options:**
- A. Match only uppercase (strict pattern matching)
- B. Match case-insensitively, normalize to uppercase for comparison with passages
- C. Match case-insensitively but preserve the case from the reply
- D. Other (please describe)

**Recommended:** A - Match only uppercase, as the handbook uses uppercase and Gemini is instructed to cite rule IDs correctly.

**Reasoning:** The handbook has uppercase IDs, the system instruction tells Gemini to cite rule IDs, and the pattern explicitly matches uppercase only.

[Answer]: A

---

## Question 5: Empty search results
If ChromaDB returns fewer than TOP_K results (or zero results), should `search()`:
- Return whatever ChromaDB provides (possibly empty list)?
- Raise an exception?
- Log a warning and return the partial results?

**Options:**
- A. Return the results as-is (empty or partial list is valid)
- B. Raise an exception if no results found
- C. Log a warning but return the results
- D. Other (please describe)

**Recommended:** A - Return whatever ChromaDB provides; the handler already handles empty passage lists gracefully.

**Reasoning:** The existing handler code checks `if passages:` and handles both empty and populated lists correctly.

[Answer]: A

---

## Assumptions

Based on the existing code and requirements, I'm assuming:

1. **ChromaDB query API:** The collection's `query()` method is called with `query_embeddings=[vector]` and `n_results=TOP_K`, returning a dict with `ids`, `distances`, and `metadatas` keys.

2. **Metadata structure:** Each passage's metadata contains `rule_id`, `title`, `text`, and `source` fields, as shown in `build_index.py`.

3. **Rule ID pattern scope:** Only the standard Finance rule IDs (like FIN-001, AUTO-001, etc.) need to be detected. No special handling for section references or other identifiers.

4. **Passage ordering:** ChromaDB returns results in best-match order by default, so we preserve that order in the returned list.

5. **Full content format:** The `full_content` field should be `"{rule_id} {title}\n\n{text}"` with exactly two newlines between the heading and text, matching the structure Gemini expects.

Please review these questions and assumptions. Mark your answer choice for each question, or note if the assumptions need adjustment.
