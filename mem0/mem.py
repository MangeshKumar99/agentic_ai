from mem0 import Memory
from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")
NEO4J_CONNECTION_URI = os.getenv("NEO4J_CONNECTION_URI")


client = OpenAI(
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    api_key=GEMINI_API_KEY
)

config = {
    "vector_store": {
        "provider": "qdrant",
        "config": {"host": "localhost", "port": 6333,"embedding_model_dims": 768, "collection_name": "mem0_gemini_768",},
    },
    "graph_store":{
        "provider": "neo4j",
        "config": {
            "url": NEO4J_CONNECTION_URI,
            "username": NEO4J_USERNAME,
            "password": NEO4J_PASSWORD,
            "database": NEO4J_USERNAME,
        }
    },
    "llm": {
        "provider": "gemini",
        "config": {"api_key": GEMINI_API_KEY,"model": "gemini-2.5-flash"},
    },
    "embedder": {
        "provider": "gemini",
        "config": {"api_key": GEMINI_API_KEY, "model": "gemini-embedding-001","embedding_dims": 768},
    }
}

mem_client = Memory.from_config(config)
while True:
    user_query = input("👤 > : ")
    search_result = mem_client.search(query=user_query, user_id="mangesh")
    print("Search Result -->",search_result)
    memories = [
    item["memory"]
    for item in search_result.get("results", [])
    if item.get("memory")
]
    memory_context = "\n".join(
    f"- {memory}" for memory in memories
)
    SYSTEM_PROMPT=f"""
    Here is the context about the user
    {memory_context}
    """
    response = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[
        {"role":"user", "content": user_query},
        {"role":"system", "content": SYSTEM_PROMPT}
    ]
    )
    ai_response = response.choices[0].message.content
    print("🤖 > : ",ai_response)
    mem_client.add(
    messages=[
        {"role":"user", "content": user_query},
        { "role":"assistant", "content": ai_response},
    ],
    user_id="mangesh"
    )
    print("Memory saved...")
