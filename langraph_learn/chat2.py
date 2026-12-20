from typing import TypedDict, Optional, Literal
from langgraph.graph import StateGraph, START, END
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

client = OpenAI(
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    api_key=GOOGLE_API_KEY
)

class State(TypedDict):
    user_query: str
    llm_output: Optional[str]
    is_good: bool
    
graph_builder = StateGraph(State)

def chatbot(state: State):
    print("chatbot node", state)
    response = client.chat.completions.create(
        model="gemini-2.5-flash",
        messages=[{"role": "user", "content": state.get("user_query")}]
    )
    state["llm_output"] = response.choices[0].message.content
    return state

def evaluate_response(state: State)  -> Literal["other_model", "endnode"]:
    print("evaluate_response node", state)
    if True:
        return "endnode"
    return "other_model"

def other_model(state: State):
    print("other_model node", state)
    response = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[{"role": "user", "content": state.get("user_query")}]
    )
    state["llm_output"] = response.choices[0].message.content
    return state

def endnode(state: State):
    print("endnode", state)
    return state

graph_builder.add_node(chatbot)
graph_builder.add_node(other_model)
graph_builder.add_node(endnode)

graph_builder.add_edge(START,"chatbot")
graph_builder.add_conditional_edges("chatbot", evaluate_response)
graph_builder.add_edge("other_model","endnode")
graph_builder.add_edge("endnode", END)

graph = graph_builder.compile()
response = graph.invoke(State({
    "user_query": "What is 2+2 ?"
}))
print
