from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
from langgraph.checkpoint.mongodb import MongoDBSaver  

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


MONGODB_URI = "localhost:27017"
with MongoDBSaver.from_conn_string(MONGODB_URI) as checkpointer:

    def chatbot(state: State):
        response = llm.invoke(state["messages"])
        return {"messages":[response]}

    graph_builder = StateGraph(State) # Initialize an empty graph with the shared State schema

    graph_builder.add_node("chatbot",chatbot)

    graph_builder.add_edge(START,"chatbot")
    graph_builder.add_edge("chatbot",END)

    graph = graph_builder.compile(checkpointer=checkpointer) # Lock/build the runnable graph

    config = {
        "configurable": {
            "thread_id": "mangesh"
        }
    }

    updated_state = graph.invoke(State({"messages":["Do you remember my name ?"]}), config=config)
    print(updated_state)

