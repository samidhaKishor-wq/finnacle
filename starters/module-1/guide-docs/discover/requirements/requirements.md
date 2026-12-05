# Requirements - Module 1: Gemini API Call

## Goal

Implement `call_gemini(message_text, system_instruction)` to send a user's question to Google's Gemini AI model and return the answer with accurate token usage counts. The function must handle transient failures by retrying up to 3 times with exponential backoff.

## Functional Requirements

### FR1: Call Gemini with correct parameters
The function must call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with:
- `model=MODEL_NAME` ("gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the system instruction that tells Gemini it's FinnacleDesk)

**How tested:** Test verifies the call receives the correct model name, the message text appears in contents, and the system_instruction is passed in the config.

### FR2: Return accurate token counts
The function must read token counts from the response's `usage_metadata` and return them as:
- `input_tokens`: from `prompt_token_count`
- `output_tokens`: from `candidates_token_count`
- `total_tokens`: from `total_token_count`

Token counts must never be estimated or invented - LangSmith uses these numbers to calculate cost.

**How tested:** Test verifies the returned `usage_metadata` dict contains the exact values from the response (12, 5, 17 in the fake response).

### FR3: Return the response text
The function must return the AI's answer text in the `reply` field. If there is no text in the response, return an empty string `""`.

**How tested:** Test verifies the returned `reply` field equals "Hello from Gemini." (the fake response text).

### FR4: Measure total duration
The function must measure the total time taken (in seconds, as a float) from start to finish, including all retry attempts, and return it in the `duration` field.

**How tested:** Test verifies `duration` is a number (int or float) and is non-negative.

### FR5: Retry failed calls with exponential backoff
If a call fails (any exception), the function must retry with exponentially increasing wait times:
- Maximum 3 attempts total (not 3 retries - the first attempt counts)
- Wait time grows between attempts: start at 1 second, double up to max 4 seconds
- Use tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`

**How tested:** Test with one failure followed by success verifies 2 calls were made. Test with 5 consecutive failures verifies exactly 3 attempts were made before giving up.

### FR6: Raise GeminiAPIError after exhausting retries
If all 3 attempts fail, the function must raise `GeminiAPIError` with a short message like "Gemini API call failed after 3 attempts".

**How tested:** Test with repeated failures verifies `GeminiAPIError` is raised and exactly 3 attempts were made.

## Guardrails

### G1: API key security
The API key must only be read from the environment variable `GEMINI_API_KEY` (loaded from `.env` by `load_dotenv()`). The key must never be:
- Printed to console or logs
- Written to any file
- Included in error messages
- Committed to git

**How enforced:** Code uses `os.getenv("GEMINI_API_KEY")` only. The validation script `check.py` confirms `.env` exists and has the key. At commit time, we run a grep check on staged files to ensure no keys leaked.

### G2: Preserve LangSmith tracing
The existing `@traceable` decorator line above the function must not be changed or removed. This ensures LangSmith receives the token counts and can calculate costs accurately.

**How enforced:** Code review before commit. The decorator is already in place and we only fill in the function body.

### G3: Keep locked files unchanged
The test file `tests/test_module1.py` is locked - we cannot modify it. Other given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`) must also remain unchanged.

**How enforced:** Only `gemini_client.py` will be modified (specifically, only the body of `call_gemini()`). Git diff will show changes to only this one file.

## Test Strategy

**Unit tests** (fake Gemini client, no API key needed):
- All tests in `tests/test_module1.py` must pass
- These use a mock client that simulates success and various failure scenarios

**Integration tests** (real API calls):
- Run `uv run ask.py "What is FinnacleDesk?" --as E012` and verify the response includes real token counts > 0
- Run `uv run check.py` and verify all checks pass, including the live Gemini API check

**Manual verification** (through the web UI):
- After implementation, student will test via POST to `/api/chat` endpoint

All tests must show real output - never estimated or assumed results.
