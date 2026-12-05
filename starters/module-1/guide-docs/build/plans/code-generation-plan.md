# Code Generation Plan - Module 1

This plan shows the step-by-step implementation of `call_gemini()` in `gemini_client.py`.

## Implementation Steps

### Step 1: Create a helper function with retry logic
- [x] Define an inner function `_make_call()` that will be decorated with `@retry`
- [x] Add the tenacity decorator: `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)`
- [x] This function will make the actual Gemini API call and can raise exceptions that trigger retries

**Why a helper:** We need to measure the total duration including retries. By putting the retry decorator on an inner function, we can capture the start time before it and the end time after all retries complete.

### Step 2: Implement the helper function body
- [x] Create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

**Why this structure:** The helper focuses only on making the call. If it raises an exception, tenacity will retry it automatically.

### Step 3: Implement the main function body - measure duration
- [x] Record start time: `start_time = time.time()`
- [x] Try to call the helper function
- [x] Record end time after the call completes: `end_time = time.time()`
- [x] Calculate duration: `duration = end_time - start_time`

**Why measure here:** This captures the total time including all retry waits and attempts.

### Step 4: Extract response data
- [x] Get the reply text from response, handling empty responses: `reply = response.text if hasattr(response, 'text') and response.text else ""`
- [x] Extract token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`

**Why check for text:** The API might return an empty response in some cases; we return "" as specified.

### Step 5: Build and return the result dict
- [x] Create the return dict with three keys:
  ```python
  return {
      "reply": reply,
      "usage_metadata": {
          "input_tokens": input_tokens,
          "output_tokens": output_tokens,
          "total_tokens": total_tokens
      },
      "duration": duration
  }
  ```

**Why this format:** The handler expects exactly these keys and structure to display token counts and timing.

### Step 6: Handle exhausted retries
- [x] Wrap the helper call in a try-except block
- [x] Catch any exception after retries are exhausted
- [x] Raise `GeminiAPIError` with a short message: `raise GeminiAPIError("Gemini API call failed after 3 attempts") from e`

**Why catch exceptions:** After tenacity's 3 attempts, it will raise the last exception. We convert it to our custom `GeminiAPIError` that the handler knows how to present to users.

## Code Structure Overview

```
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """...(docstring stays)..."""
    
    @retry(...)
    def _make_call():
        # Create client and call API
        # Return response
    
    start_time = time.time()
    try:
        response = _make_call()
    except Exception as e:
        # Raise GeminiAPIError
    
    end_time = time.time()
    duration = end_time - start_time
    
    # Extract reply and tokens
    # Build result dict
    # Return result
```

## Verification After Each Step

As I implement each step, I'll verify:
- The imports at the top of the file already include everything needed (genai, types, tenacity decorators, time, os)
- The `@traceable` decorator line above the function signature remains unchanged
- No logging of API keys or sensitive data
- Code follows Python conventions and matches the project's style

## Final Verification

After completing all steps:
- [x] Run `uv run pytest tests/test_module1.py` - all tests pass (except live test which is skipped)
- [ ] Run `uv run ask.py "What is FinnacleDesk?" --as E012` - prints reply with real token counts (needs .env with API keys)
- [ ] Run `uv run check.py` - all checks pass (needs .env with API keys)
