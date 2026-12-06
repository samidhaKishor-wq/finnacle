"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the LangGraph agent."""
    conversation: list[types.Content]
    ai_calls: int
    steps: list[dict]
    reply: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    session: ClientSession
    asker_id: str


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model, update state with its response."""
    # Get available tools from MCP
    tools = await list_tools(state["session"])
    
    # Call the model
    result = await call_model(state["conversation"], tools)
    
    # Increment AI call count
    state["ai_calls"] += 1
    
    # Append the AI step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Accumulate tokens
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Append model's Content to conversation
    state["conversation"].append(result["content"])
    
    # If result has text, update reply
    if result["text"]:
        state["reply"] = result["text"]
    
    return state


async def tool_step(state: AgentState) -> AgentState:
    """Call each requested tool, update state with results."""
    # Get the tool calls from the last message
    last_content = state["conversation"][-1]
    tool_calls = [p.function_call for p in last_content.parts if p.function_call]
    
    # Call each tool
    calls_and_results = []
    for call in tool_calls:
        start = time.time()
        try:
            # Call the tool
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
        except Exception as e:
            # On error, stop the agent immediately (Q5 answer: B)
            result = e
            seconds = round(time.time() - start, 2)
            state["steps"].append(tool_step(call.name, result, seconds))
            calls_and_results.append((call, result))
            break
        
        # Record elapsed time
        seconds = round(time.time() - start, 2)
        
        # Append tool step
        state["steps"].append(make_tool_step(call.name, result, seconds))
        
        # Add to tool_results for citation logic
        state["tool_results"].append({"name": call.name, "data": result})
        
        # Collect for tool reply
        calls_and_results.append((call, result))
    
    # Create tool reply message for Gemini
    state["conversation"].append(tool_reply(calls_and_results))
    
    return state


def route_after_model(state: AgentState) -> str:
    """Decide where to go next: tools or end."""
    # Check if we've hit the limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Get the last message from conversation
    last_content = state["conversation"][-1]
    
    # Check if model asked for tools
    has_tool_calls = any(hasattr(p, "function_call") and p.function_call for p in last_content.parts)
    
    if has_tool_calls:
        return "tools"
    else:
        return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Build the LangGraph StateGraph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step)
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Add conditional edge from model
    graph.add_conditional_edges("model", route_after_model)
    
    # Add edge from tools back to model
    graph.add_edge("tools", "model")
    
    # Compile the graph
    app = graph.compile()
    
    # Create initial state
    initial_state = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "steps": [],
        "reply": "",
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "session": session,
        "asker_id": asker_id,
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return result dict
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
