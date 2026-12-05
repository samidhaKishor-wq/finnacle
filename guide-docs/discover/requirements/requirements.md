# Module 2 Requirements: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance questions from the company handbook instead of Gemini's training data. The desk must find relevant handbook rules, give them to Gemini as context, and show only rules that were actually found as sources—never showing made-up rule IDs like FIN-099.

## Functional Requirements

### FR1: Parse handbook into individual rules
**What:** Split the handbook text into one passage per rule, extracting the rule ID, title, and text for each.

**How it works:** The handbook has rules formatted as headings like `### **FIN-001 Meals**`. The pattern `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` matches these (group 1 = rule ID, group 2 = title). Each rule's text runs from after its heading to the start of the next heading, with leading/trailing whitespace stripped.

**Output:** A list of dicts, each with `rule_id`, `title`, `text`, and `full_content` (formatted as `"{rule_id} {title}\n\n{text}"`).

**Tested by:** `test_the_handbook_splits_into_its_12_rules()` checks we get exactly 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 has the meals content without swallowing FIN-003.

### FR2: Find closest rules by semantic similarity
**What:** Given a question, return the TOP_K (5) most relevant handbook passages, ranked by similarity.

**How it works:** Convert the question to a vector using `embed_question()`, query the ChromaDB collection using `open_collection()`, and calculate scores as `1 - cosine_distance`, clamped to [0, 1]. Each result includes the rule's metadata (rule_id, title, text, source) plus the score.

**Output:** A list of up to 5 passage dicts, best match first, each with `rule_id`, `title`, `text`, `source`, and `score` (0.0 to 1.0).

**Tested by:** `test_the_closest_rule_comes_first()` verifies the fake embedder returns FIN-003 first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` checks descending scores and correct fields.

### FR3: Extract only real rule IDs from replies
**What:** Extract rule IDs that Gemini mentions in its reply, keeping only those that the search actually found, in the order the reply first mentions them.

**How it works:** Use regex `\b[A-Z]+-\d{3}\b` to find all rule IDs in the reply. Filter to only IDs present in the passages list. Keep each ID once at its first occurrence, preserving the mention order.

**Output:** A list of rule ID strings (e.g., `["FIN-001", "FIN-003"]`).

**Tested by:** `test_only_rule_ids_the_search_found_are_kept()` checks that FIN-099 is excluded when passages only contain FIN-001 and FIN-003. `test_a_made_up_rule_is_never_shown_as_a_source()` verifies through the full handler that FIN-099 doesn't appear in citations.

## Guardrails

### G1: Never show fabricated rule IDs as sources
**What must never happen:** A rule ID that the search didn't find (like FIN-099) must never appear in the citations list shown to users.

**How enforced:** `found_rule_ids()` filters the reply's IDs against the passages list. Only IDs present in `passages` can be returned. The handler uses this filtered list to build citations.

**Tested by:** `test_a_made_up_rule_is_never_shown_as_a_source()` has Gemini reply with "FIN-099" when only FIN-001 was found, confirming FIN-099 doesn't appear in citations.

### G2: Preserve rule text boundaries
**What must never happen:** One rule's text must not include the next rule's heading or content.

**How enforced:** `split_into_rules()` captures text only between consecutive headings. Each rule's text ends where the next rule's heading begins (or at end of document).

**Tested by:** `test_each_rule_has_its_id_title_and_text()` checks FIN-001 contains "2,500" (its own limit) but not "FIN-003" (the next rule).

### G3: Keep scores in valid range
**What must never happen:** Score values outside [0, 1] must not be returned.

**How enforced:** Scores are clamped using `max(0.0, min(1.0, 1 - distance))` to handle any edge cases in ChromaDB distance values.

**Tested by:** `test_passages_are_best_first_with_all_their_fields()` asserts `all(0.0 <= s <= 1.0 for s in scores)`.

## Testing Summary

All requirements tested by existing `tests/test_module2.py`:
- Splitting: 2 tests verify correct parsing and boundaries
- Searching: 2 tests verify scoring and ordering with fake embedder
- Filtering: 2 tests verify only real IDs are kept
- Integration: Handler test verifies end-to-end behavior

Manual verification via CLI:
- `uv run build_index.py` must end with "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` must cite FIN-001
- `uv run ask.py "What does rule FIN-099 say?" --as E012` must show no FIN-099 citation
