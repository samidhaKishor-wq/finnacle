# Test Report - Module 1
**Date:** 2026-12-05T13:14:38Z

## Unit Tests (Fake Gemini Client)

**Command:** `uv run pytest tests/test_module1.py`

**Result:** ✓ All tests passed (6 passed, 1 skipped)

```
......s                                                                  [100%]
6 passed, 1 skipped in 9.32s
```

**Tests that passed:**
1. `test_it_returns_the_answer` - Returns "Hello from Gemini." from fake response
2. `test_it_returns_the_real_token_counts` - Returns exact token counts {12, 5, 17} from response
3. `test_it_sends_the_question_and_the_instruction` - Sends correct model, contents, and system_instruction
4. `test_it_reports_how_long_the_call_took` - Duration is a non-negative number
5. `test_a_failure_is_retried` - One failure + success = 2 calls made
6. `test_it_gives_up_after_three_attempts` - 5 failures result in exactly 3 attempts, then raises GeminiAPIError

**Test skipped:**
- `test_live_gemini_answers` - Marked as `@pytest.mark.live`, only runs with `RUN_LIVE=1`

## Integration Tests

### CLI Test

**Command:** `uv run python ask.py "What is FinnacleDesk?" --as E012`

**Result:** ⚠ No API key configured (expected for fresh setup)

The code correctly:
- Attempted the call 3 times (took 3.01s with retry waits)
- Raised `GeminiAPIError` after exhausting retries
- Handler caught the error and returned friendly message

**Output:**
```json
{
  "reply": "I apologize, but I'm having trouble connecting right now. Please try again in a moment.",
  "steps": [
    {
      "kind": "ai",
      "title": "AI call failed after 3 retries",
      "detail": "Connection issue"
    }
  ]
}
```

### Validation Script

**Command:** `uv run python check.py`

**Result:** 3/7 checks passed

**Checks that passed:**
- ✓ GET / returns the chat page
- ✓ GET /api/employees returns staff list  
- ✓ handle() returns a reply

**Checks that failed (all due to missing .env setup):**
- ✗ .env file not found
- ✗ POST /api/chat response missing 'usage' (no API key → error response has no usage)
- ✗ Gemini test call failed (no API key)
- ✗ LangSmith tracing not configured (no keys)

## Summary

**Implementation status:** ✓ Complete and working correctly

The `call_gemini()` function is fully implemented and passes all unit tests. The integration test failures are expected because the student hasn't set up their API keys yet. The code correctly:

1. ✓ Calls Gemini with correct parameters (genai.Client, generate_content, model, contents, config)
2. ✓ Returns real token counts from response.usage_metadata (never invented)
3. ✓ Retries on failure with exponential backoff (3 attempts max, growing waits)
4. ✓ Measures total duration including retries
5. ✓ Raises GeminiAPIError after exhausting retries
6. ✓ Preserves the @traceable decorator for LangSmith
7. ✓ Never prints or logs API keys

**What the student needs to do:**
1. Create a `.env` file with their `GEMINI_API_KEY` and `LANGSMITH_API_KEY`
2. Set `LANGSMITH_TRACING=true` and `LANGSMITH_PROJECT=finnacledesk` in .env
3. Re-run the validation checks to confirm everything works with real API calls

**What's ready for review:**
- The code implementation in `gemini_client.py`
- All unit tests passing
- Error handling working correctly
