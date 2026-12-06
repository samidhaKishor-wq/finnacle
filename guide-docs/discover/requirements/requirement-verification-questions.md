# Module 3b: Requirement Verification Questions

## Question 1: Staff ID pattern matching strictness

The guard needs to detect staff IDs like E012 or e012 in a message. How strict should the pattern matching be?

A. Match only the exact pattern `E` or `e` followed by exactly three digits (E012, e012), nothing more  
B. Match `E` or `e` followed by any number of digits (E12, e0123, E1)  
C. Match `E` or `e` followed by digits, allowing optional spaces (E 012, e 012)  
D. Other (please describe)

**Recommended: A**  
Reason: Staff IDs in `data/employees.csv` follow the exact format E### (letter E, three digits). Matching that exact pattern prevents false positives and keeps the guard simple.

[Answer]:A

---

## Question 2: What if multiple staff IDs appear in one message?

If a message mentions "Compare E012's claims with E017's claims", should the guard:

A. Refuse if any staff ID other than the asker's appears  
B. Refuse only if all staff IDs are different from the asker's  
C. Allow it (the tool will only return the asker's data anyway)  
D. Other (please describe)

**Recommended: A**  
Reason: The requirement says "a question about another employee's claims is refused before any AI call". Even mentioning another ID suggests intent to access their data, so refuse immediately for privacy.

[Answer]: A

---

## Question 3: LangGraph state structure

The agent needs to track the conversation, AI calls count, steps, tokens, and tool results. Should the state be:

A. A TypedDict with fields: `conversation` (list of Content), `ai_calls` (int), `steps` (list), `reply` (str), `tokens` (dict), `tool_results` (list)  
B. A Pydantic model with the same fields, for validation  
C. A simple dict with those keys, relying on Python's duck typing  
D. Other (please describe)

**Recommended: A**  
Reason: LangGraph's `StateGraph` works well with TypedDict. It's clearer than a plain dict and lighter than Pydantic for this internal state that doesn't cross API boundaries.

[Answer]: A

---

## Question 4: When the agent hits the 4-call limit

If the model asks for a tool on the 4th AI call but hasn't given a final answer yet, should the agent:

A. Stop immediately without calling the tool, return whatever reply text exists (may be empty)  
B. Call the tool, then stop without asking the model again  
C. Call the tool and make one more (5th) AI call to get a proper answer  
D. Other (please describe)

**Recommended: A**  
Reason: The requirement is "stops after 4 AI calls". If the model hasn't answered by then, return an empty reply. The handler already has a fallback message for this case.

[Answer]: A

---

## Question 5: Tool call errors

If a tool call fails (raises an exception), should the agent:

A. Pass the error back to the model in the next message, let it see the error and respond  
B. Stop the agent loop immediately and return an error reply  
C. Skip the failed tool and continue as if it returned empty data  
D. Other (please describe)

**Recommended: A**  
Reason: The given `model_tools.py` already has logic to handle tool errors: `tool_step()` formats them, and `tool_reply()` sends them to the model as `{"error": str(result)}`. The model can then explain the problem to the user.

[Answer]:B

---

## Question 6: Initial conversation content

The agent starts with the user's text. Should the conversation be:

A. `[types.Content(role="user", parts=[types.Part(text=text)])]` as shown in the docstring  
B. Include system instruction in the conversation (not just in the model config)  
C. Pre-populate with example messages to guide the model  
D. Other (please describe)

**Recommended: A**  
Reason: The docstring already specifies this format, and `model_tools.py` sends the system instruction separately in the config. Keep it simple and follow the given pattern.

[Answer]: A

---

## Assumptions

1. The `call_model()` function in `model_tools.py` already handles the system instruction and tool declarations, so the agent only manages the conversation history.

2. The guard's refusal format `{"title": "...", "reason": "..."}` matches what `handler.py` expects when it calls `_refusal()`.

3. The staff ID check is case-insensitive (E012 and e012 are the same) but the letter must be E, not other letters.

4. The agent returns the state's data as a dict at the end, not the LangGraph state object itself.

5. The "steps in order" means chronological: AI call 1, tool calls from that turn, AI call 2, tool calls from that turn, etc.

6. The `tool_results` list accumulates all tool calls across all turns, with their actual returned data, for the citation logic in `handler.py`.
