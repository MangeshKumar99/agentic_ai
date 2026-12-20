from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv

load_dotenv()


llm = init_chat_model(
    model="gemini-2.5-flash",
    model_provider="google_genai",
)

class State(TypedDict):
    # Shared graph state (context): user inputs, AI replies, and tool outputs
    # are continuously appended to `messages` at every step (never overwritten;
    # messages with a matching ID are updated in place).
    messages: Annotated[list, add_messages]

graph_builder = StateGraph(State) # Initialize an empty graph with the shared State schema

def chatbot(state: State):
    response = llm.invoke(state["messages"])
    return {"messages":[response]}

def samplenode(state: State):
    return {"messages":["Hey there, this is a message from the sample node"]}


graph_builder.add_node("chatbot",chatbot)
graph_builder.add_node("samplenode",samplenode)

graph_builder.add_edge(START,"chatbot")
graph_builder.add_edge("chatbot","samplenode")
graph_builder.add_edge("samplenode",END)

graph = graph_builder.compile() # Lock/build the runnable graph

updated_state = graph.invoke(State({"messages":["Hi, my name is Kumar Mangesh"]}))
print(updated_state)

