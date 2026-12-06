# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - `split_into_rules()` function
**What changes:** Implement the function that parses handbook text into individual rule passages.

**Current state:** Raises `NotImplementedError`.

**After change:** 
- Uses `RULE_ID_PATTERN` regex to find all rule headings with their positions
- Extracts rule_id (group 1) and title (group 2) from each match
- Captures text from end of one heading to start of the next
- Strips leading/trailing whitespace from text
- Returns list of dicts with `rule_id`, `title`, `text`, and `full_content`

**Lines affected:** ~15-20 lines of implementation code.

---

### 2. `handbook_search.py` - `search()` function
**What changes:** Implement semantic search over the handbook using ChromaDB.

**Current state:** Raises `NotImplementedError`.

**After change:**
- Calls `embed_question(question)` to get the query vector
- Calls `open_collection()` to get the ChromaDB collection
- Queries collection with `query(query_embeddings=[vector], n_results=TOP_K)`
- Extracts results from ChromaDB's response structure
- Calculates score as `max(0.0, min(1.0, 1 - distance))` for each result
- Builds list of passage dicts with metadata fields plus score
- Returns passages in best-first order

**Lines affected:** ~20-25 lines of implementation code.

---

### 3. `handbook_search.py` - `found_rule_ids()` function
**What changes:** Filter rule IDs from Gemini's reply to only include those the search found.

**Current state:** Raises `NotImplementedError`.

**After change:**
- Uses `RULE_ID` regex pattern to find all IDs in the reply text
- Builds a set of rule IDs from the passages list for fast lookup
- Filters found IDs to only those in the passages set
- Preserves first-occurrence order using a seen-set to deduplicate
- Returns list of rule ID strings

**Lines affected:** ~10-12 lines of implementation code.

---

## Tests to Run

### Automated tests
1. `uv run pytest tests/test_module2.py` - All 6 tests must pass (live test skipped without RUN_LIVE=1)
2. `uv run check.py` - Code quality checks (formatting, imports, etc.)

### Manual verification
3. `uv run build_index.py` - Must complete with "Rules indexed: 12"
4. `uv run ask.py "What is my meal limit?" --as E012` - Must cite FIN-001
5. `uv run ask.py "What does rule FIN-099 say?" --as E012` - Must not cite FIN-099

---

## What We Will Not Do

- **Not changing** any existing helper functions (`download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()`, `open_collection()`, `embed_question()`)
- **Not changing** `handler.py`, `main.py`, or the UI code
- **Not changing** the locked test file `tests/test_module2.py`
- **Not adding** any new dependencies beyond what's already in `pyproject.toml`
- **Not modifying** the ChromaDB collection structure or embedding approach
- **Not implementing** any additional features beyond the three required functions

---

## Order of Implementation

1. **First:** `split_into_rules()` - Foundation for the index building
2. **Second:** `search()` - Enables handbook queries
3. **Third:** `found_rule_ids()` - Filters citations to prevent fake IDs

This order allows incremental testing: build the index first, then test search, then verify filtering through the handler.
