# Requirements Questions - Module 1

Before writing the requirements, I need to clarify a few details about how `call_gemini()` should behave.

## Question 1: How should we handle responses with no text?

If Gemini's response has no text content (empty or None), what should the function return in the "reply" field?

A. Return an empty string `" no string"` as described in the docstring  
B. Return a default message like "No response from AI"  
C. Raise an exception  
D. Other (please describe)

**Recommended:** A - The docstring already specifies returning `""` if there is no text, and the handler has logic to deal with that.

[Answer]: A

## Question 2: What exceptions should trigger a retry?

The tests show a `RuntimeError` being retried. Should we retry on all exceptions, or only certain types?

A. Retry on all exceptions from the Gemini call  
B. Retry only on network/transient errors (like 503, timeouts, connection errors)  
C. Retry on RuntimeError and similar exceptions, but not on authentication errors  
D. Other (please describe)

**Recommended:** A - The simplest approach for now. We can refine later if needed. The tests use RuntimeError as an example of a retryable failure.

[Answer]: A

## Question 3: What message should GeminiAPIError contain?

After 3 failed attempts, what should the error message say?

A. A generic message like "Gemini API call failed after 3 attempts"  
B. Include the last error's details  
C. Just say "API error"  
D. Other (please describe)

**Recommended:** A - Short and clear, as the rules specify "a short message". The handler will turn it into a user-friendly message anyway.

[Answer]: A

## Question 4: Should we validate the system_instruction parameter?

Should the function check if system_instruction is provided and valid?

A. No validation - pass whatever we receive to Gemini  
B. Validate that it's a non-empty string  
C. Provide a default if None is passed  
D. Other (please describe)

**Recommended:** A - The handler always provides a system instruction, and Gemini's API will handle any issues. Keep it simple.

[Answer]: A

## Question 5: How should we measure duration?

Should duration include only the successful call, or the total time including all retries?

A. Total time including all retry attempts (as stated in the docstring)  
B. Only the time of the final successful call  
C. Average time across all attempts  
D. Other (please describe)

**Recommended:** A - The docstring says "including any retries", so we measure from start to finish of the whole operation.

[Answer]: A

## Assumptions

If you approve the recommended answers above, I'm making these assumptions:

1. **Retry decorator placement:** We'll use tenacity's `@retry` decorator on a helper function that makes the actual API call, so we can measure total duration around it
2. **Response structure:** Gemini's response object has `.text` for the content and `.usage_metadata` with the three token count fields
3. **Error handling:** Any exception during the call will trigger a retry, up to 3 attempts total
4. **Return format:** The function returns a plain Python dict with the three keys as specified in the docstring

Please confirm these assumptions are correct, or let me know what I should change.
