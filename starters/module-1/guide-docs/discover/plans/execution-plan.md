# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py` - Fill in the `call_gemini()` function body
**Current state:** The function raises `NotImplementedError`

**What will change:** Replace the single line `raise NotImplementedError(...)` with the complete implementation that:
- Creates a Gemini client with the API key from environment
- Wraps the API call in a retry decorator (tenacity)
- Measures total duration including retries
- Calls Gemini's `generate_content()` with the correct parameters
- Extracts the response text and token counts
- Returns a dict with `reply`, `usage_metadata`, and `duration`
- Raises `GeminiAPIError` if all retries fail

**Lines affected:** Approximately lines 42-43 (the function body), replacing 1 line with ~30-40 lines

## Tests to Write

No new test files are needed. The locked test file `tests/test_module1.py` already contains all the tests:
- Returns the answer text
- Returns real token counts (not invented)
- Sends correct model, contents, and system instruction
- Reports duration
- Retries on failure (1 failure + success = 2 calls)
- Gives up after 3 attempts
- Live test with real Gemini (runs only if `RUN_LIVE=1`)

We will verify these all pass after implementation.

## What Will Not Change

### Files that stay as-is:
- `handler.py` - Already handles `call_gemini()` responses correctly
- `main.py` - The FastAPI server
- `ask.py` - The CLI tool
- `check.py` - The validation script
- `ui/` directory - The chat page HTML/CSS/JS
- `tests/test_module1.py` - Locked test file
- `pyproject.toml` - Dependencies and versions are correct
- `.env` - API keys stay in environment file

### In `gemini_client.py`, these stay as-is:
- All imports (already has everything we need)
- `load_dotenv()` call
- Logging configuration
- `MODEL_NAME = "gemini-3.5-flash-lite"`
- `GeminiAPIError` class definition
- The `@traceable` decorator line above `call_gemini()`
- The function signature: `def call_gemini(message_text: str, system_instruction: str) -> dict:`
- The docstring

## Verification Steps

After implementation:

1. **Unit tests:** Run `uv run pytest tests/test_module1.py` - all tests except the live one should pass
2. **CLI integration test:** Run `uv run ask.py "What is FinnacleDesk?" --as E012` - should print a reply with token counts > 0
3. **Full validation:** Run `uv run check.py` - all 7 checks should pass

## Implementation Strategy

This is a single, focused change. The work is done in one file, in one function. The implementation approach:

1. Use tenacity's `@retry` decorator to handle the retry logic automatically
2. Measure start time before the call, end time after, calculate duration
3. Create the Gemini client and call `generate_content()` 
4. Extract text from response (use `.text` or handle empty)
5. Extract token counts from `response.usage_metadata`
6. Return the dict in the format the handler expects
7. Catch all exceptions and let tenacity retry; after 3 attempts, raise `GeminiAPIError`

The retry decorator handles the exponential backoff and attempt counting for us, so the actual code will be straightforward.
