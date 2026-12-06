"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import Any

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession
from typing_extensions import TypedDict

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State tracked through the agent loop."""
    conversation: list[types.Content]
    ai_calls: int
    steps: list[dict]
    tool_results: list[dict]
    reply: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    # Extra fields to pass data between nodes
    session: Any  # ClientSession
    asker_id: str
    last_tool_calls: list  # Tool calls from the last model response


async def run_model(state: AgentState) -> AgentState:
    """Model step: call the AI model and update state."""
    tools = await list_tools(state["session"])
    result = await call_model(state["conversation"], tools)
    
    # Increment AI call counter
    ai_calls = state["ai_calls"] + 1
    
    # Append model's response to conversation
    conversation = state["conversation"] + [result["content"]]
    
    # Add AI step to the steps list
    steps = state["steps"] + [ai_step(ai_calls, result)]
    
    # Update token counts
    usage = result["usage_metadata"]
    input_tokens = state["input_tokens"] + usage["input_tokens"]
    output_tokens = state["output_tokens"] + usage["output_tokens"]
    total_tokens = state["total_tokens"] + usage["total_tokens"]
    
    # Update reply (may be empty if only tool calls)
    reply = result["text"]
    
    # Store tool calls for the next step
    last_tool_calls = result["tool_calls"]
    
    return {
        **state,
        "conversation": conversation,
        "ai_calls": ai_calls,
        "steps": steps,
        "reply": reply,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "last_tool_calls": last_tool_calls,
    }


async def run_tools(state: AgentState) -> AgentState:
    """Tool step: call each requested tool and update state."""
    calls_and_results = []
    steps = state["steps"]
    tool_results = state["tool_results"]
    
    for call in state["last_tool_calls"]:
        start = time.time()
        try:
            result = await call_tool(
                state["session"],
                call.name,
                call.args,
                state["asker_id"]
            )
            calls_and_results.append((call, result))
            seconds = time.time() - start
            
            # Add tool step to steps list
            steps = steps + [tool_step(call.name, result, seconds)]
            
            # Add to tool results
            tool_results = tool_results + [{"name": call.name, "data": result}]
            
        except Exception as e:
            calls_and_results.append((call, e))
            seconds = time.time() - start
            
            # Add failed tool step
            steps = steps + [tool_step(call.name, e, seconds)]
            
            # Still add to tool results (with error)
            tool_results = tool_results + [{"name": call.name, "data": str(e)}]
    
    # Build the tool reply message for the model
    tool_reply_content = tool_reply(calls_and_results)
    conversation = state["conversation"] + [tool_reply_content]
    
    return {
        **state,
        "conversation": conversation,
        "steps": steps,
        "tool_results": tool_results,
    }


def should_continue(state: AgentState) -> str:
    """Routing edge: continue to tools, or end?"""
    # Stop if we've hit the limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Stop if no tool calls were made
    if not state.get("last_tool_calls"):
        return END
    
    # Continue to tools
    return "tools"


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
    # Initialize state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "session": session,
        "asker_id": asker_id,
        "last_tool_calls": [],
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", run_model)
    graph.add_node("tools", run_tools)
    
    # Add edges
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", should_continue)
    graph.add_edge("tools", "model")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
