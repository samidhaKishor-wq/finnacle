# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule heading matches using `RULE_ID_PATTERN.finditer(text)`
- [x] Store each match's position, rule_id (group 1), and title (group 2)
- [x] Loop through matches to extract text between consecutive headings
- [x] For each rule, capture text from end of current heading to start of next heading (or end of document)
- [x] Strip leading and trailing whitespace from each rule's text
- [x] Build the `full_content` string as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with `rule_id`, `title`, `text`, and `full_content` fields
- [x] Verify: Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules`
- [x] Verify: Run `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text`

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query embedding vector
- [x] Call `open_collection()` to get the ChromaDB collection
- [x] Query the collection: `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract the response structure (ChromaDB returns dict with `ids`, `distances`, `metadatas` as lists of lists)
- [x] Loop through results (use index to match ids, distances, metadatas together)
- [x] For each result, calculate score: `max(0.0, min(1.0, 1 - distance))`
- [x] Build passage dict with fields from metadata plus the calculated score
- [x] Return the list of passage dicts (already in best-first order from ChromaDB)
- [x] Verify: Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first`
- [x] Verify: Run `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields`

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Extract all rule IDs from reply using `RULE_ID.findall(reply)`
- [x] Build a set of valid rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Create empty result list and seen set for deduplication
- [x] Loop through IDs found in reply (in order)
- [x] For each ID: if it's in valid_ids and not in seen, add to result and mark as seen
- [x] Return the filtered, deduplicated list of rule IDs
- [x] Verify: Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept`
- [x] Verify: Run `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source`

### Step 4: Run all tests
- [x] Run `uv run pytest tests/test_module2.py` - all 6 non-live tests must pass
- [x] Run `uv run check.py` - all checks must pass

### Step 5: Build index and manual verification
- [x] Run `uv run build_index.py` - verify output ends with "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` - verify FIN-001 is cited
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` - verify no FIN-099 citation

### Step 6: Final verification
- [x] Review all changed files for code quality
- [x] Confirm no changes to locked/given files
- [x] Verify all success criteria are met
