# Code Generation Plan: Module 3b — The Guard and the Agent

## Step 1: Implement the guard function in `guard.py`
- [x] Import `re` module for regular expressions
- [x] Write the `refusal_for(text, asker_id)` function:
  - [x] Use `re.findall(r'\b[Ee]\d{3}\b', text)` to find all staff IDs in the message
  - [x] Normalize the asker_id to uppercase for comparison
  - [x] Check each found ID: if any ID (uppercased) doesn't equal the asker's ID, return refusal
  - [x] The refusal dict has `{"title": "Access denied", "reason": "You can only view your own information."}`
  - [x] If no other employee IDs found, return `None`
- [x] Remove the `NotImplementedError` placeholder

## Step 2: Set up imports and constants in `agent.py`
- [x] Import `time` for timing tool calls
- [x] Import `TypedDict` from `typing` for state structure
- [x] Import `StateGraph`, `END` from `langgraph.graph`
- [x] Import `types` from `google.genai` for Content objects
- [x] Import `ClientSession` from `mcp` (already there)
- [x] Import all helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Keep the `MAX_AI_CALLS = 4` constant

## Step 3: Define the `AgentState` TypedDict
- [x] Create `class AgentState(TypedDict)` with fields:
  - [x] `conversation: list[types.Content]` — the message history for Gemini
  - [x] `ai_calls: int` — count of AI calls made so far
  - [x] `steps: list[dict]` — the "What I did" steps shown to the user
  - [x] `reply: str` — the model's final answer text
  - [x] `input_tokens: int` — sum of input tokens across all AI calls
  - [x] `output_tokens: int` — sum of output tokens across all AI calls
  - [x] `total_tokens: int` — sum of total tokens across all AI calls
  - [x] `tool_results: list[dict]` — list of `{"name": ..., "data": ...}` for citations
  - [x] `session: ClientSession` — the MCP session (passed through state)
  - [x] `asker_id: str` — who is asking (passed through state)

## Step 4: Write the `model_step` function
- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] Get the tools: `tools = await list_tools(state["session"])`
- [x] Call the model: `result = await call_model(state["conversation"], tools)`
- [x] Increment AI call count: `state["ai_calls"] += 1`
- [x] Append the AI step: `state["steps"].append(ai_step(state["ai_calls"], result))`
- [x] Accumulate tokens:
  - [x] `state["input_tokens"] += result["usage_metadata"]["input_tokens"]`
  - [x] `state["output_tokens"] += result["usage_metadata"]["output_tokens"]`
  - [x] `state["total_tokens"] += result["usage_metadata"]["total_tokens"]`
- [x] Append model's Content to conversation: `state["conversation"].append(result["content"])`
- [x] If result has text, update reply: `if result["text"]: state["reply"] = result["text"]`
- [x] Return the updated state

## Step 5: Write the `tool_step` function
- [x] Define `async def tool_step(state: AgentState) -> AgentState`
- [x] Get the tool calls from the last message: `last_content = state["conversation"][-1]`
- [x] Extract tool calls: `tool_calls = [p.function_call for p in last_content.parts if p.function_call]`
- [x] Create empty list for call-result pairs: `calls_and_results = []`
- [x] Loop through each tool call:
  - [x] Record start time: `start = time.time()`
  - [x] Try calling the tool: `result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])`
  - [x] On exception, catch it and store the exception as the result
  - [x] Record elapsed time: `seconds = round(time.time() - start, 2)`
  - [x] Append tool step: `state["steps"].append(tool_step(call.name, result, seconds))`
  - [x] If result is not an exception, add to tool_results: `state["tool_results"].append({"name": call.name, "data": result})`
  - [x] Append (call, result) to calls_and_results
  - [x] If result is an exception, break the loop (stop agent on error per Q5 answer)
- [x] Create tool reply message: `state["conversation"].append(tool_reply(calls_and_results))`
- [x] Return the updated state

## Step 6: Write the `route_after_model` function
- [x] Define `def route_after_model(state: AgentState) -> str`
- [x] Check if we've hit the limit: `if state["ai_calls"] >= MAX_AI_CALLS: return END`
- [x] Get the last message from conversation: `last_content = state["conversation"][-1]`
- [x] Check if model asked for tools: `has_tool_calls = any(p.function_call for p in last_content.parts if hasattr(p, "function_call"))`
- [x] If has tool calls, return `"tools"`, else return `END`

## Step 7: Build and run the LangGraph StateGraph
- [x] In `answer(session, text, asker_id)`, create the graph: `graph = StateGraph(AgentState)`
- [x] Add the model node: `graph.add_node("model", model_step)`
- [x] Add the tool node: `graph.add_node("tools", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model")`
- [x] Add conditional edge from model: `graph.add_conditional_edges("model", route_after_model)`
- [x] Add edge from tools back to model: `graph.add_edge("tools", "model")`
- [x] Compile the graph: `app = graph.compile()`
- [x] Create initial state with the user's message:
  - [x] `initial_state = {`
  - [x] `"conversation": [types.Content(role="user", parts=[types.Part(text=text)])],`
  - [x] `"ai_calls": 0, "steps": [], "reply": "",`
  - [x] `"input_tokens": 0, "output_tokens": 0, "total_tokens": 0,`
  - [x] `"tool_results": [], "session": session, "asker_id": asker_id}`
- [x] Run the graph: `final_state = await app.ainvoke(initial_state)`
- [x] Return the result dict:
  - [x] `return {`
  - [x] `"reply": final_state["reply"],`
  - [x] `"steps": final_state["steps"],`
  - [x] `"ai_calls": final_state["ai_calls"],`
  - [x] `"input_tokens": final_state["input_tokens"],`
  - [x] `"output_tokens": final_state["output_tokens"],`
  - [x] `"total_tokens": final_state["total_tokens"],`
  - [x] `"tool_results": final_state["tool_results"]}`

## Step 8: Run the tests
- [x] Run `uv run pytest tests/test_module3b.py` and confirm all tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify it's refused with no AI/tool steps
- [x] Run `uv run check.py` and confirm all checks pass

## Step 9: Write test report
- [x] Document the test results with real quoted output
- [x] Verify against the module checklist
- [x] Report any issues found
